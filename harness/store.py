"""What must survive a restart: orders, stages with their cost, releases and deliveries, in one SQLite file.

A delivery has two results. `answer` is what Sim Hours was told, written once and never changed. `outcome` is how
the work really ended, which comes later when the answer was `deferred`.
"""

import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .contract import Delivered, OrderState, Release, World
from .trace import Trace

SCHEMA = """
create table if not exists orders (
  run_id text not null, order_id text not null, kind text not null, product_id text not null,
  client_name text not null, request_text text not null, world text not null, virtual_now text not null,
  model_gateway text, state text not null default 'queued', stage text not null default '', note text not null default '',
  release text, received_at real not null, updated_at real not null,
  primary key (run_id, order_id));
create table if not exists stages (
  id integer primary key, run_id text not null, order_id text not null, product_id text not null, stage text not null,
  harness text not null, model text not null, most_usd real not null, started_at real not null, finished_at real,
  outcome text, cost_usd real, tokens_in integer, tokens_out integer, commit_sha text, note text);
create table if not exists releases (
  product_id text not null, version text not null, repo_url text not null, commit_sha text not null, notes text not null,
  url text not null, live integer not null default 0, released_at real not null, switched_at real,
  primary key (product_id, version));
create unique index if not exists one_live_release on releases (product_id) where live = 1;
create table if not exists deliveries (
  product_id text not null, request_id text not null, kind text not null, virtual_now text not null,
  payload text not null, received_at real not null, answer text, answered_at real, outcome text, finished_at real,
  attempts integer not null default 0, last_error text,
  primary key (product_id, request_id));
"""

FINISHED: tuple[OrderState, ...] = ("live", "failed")


@dataclass(frozen=True)
class Order:
    run_id: str
    order_id: str
    kind: str
    product_id: str
    client_name: str
    request_text: str
    world: World
    virtual_now: str
    model_gateway: dict[str, Any] | None
    state: OrderState
    stage: str
    note: str
    release: Release | None


@dataclass(frozen=True)
class Caps:
    """The most model money one order, and one whole run, may use."""

    order_usd: float = 1.0
    run_usd: float | None = None


class OverBudget(Exception):
    pass


@dataclass
class StageWork:
    """What a stage reports about itself. A stage that never reports its cost is counted at the most it could have cost."""

    outcome: str = "passed"
    cost_usd: float | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    commit_sha: str = ""
    note: str = ""


@dataclass(frozen=True)
class LiveRelease:
    version: str
    url: str


class Store:
    def __init__(self, path: Path | str, traces: Path | None = None):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.trace = Trace(traces)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma journal_mode = wal")
        self.db.executescript(SCHEMA)
        for row in self.db.execute("select * from orders"):
            self.trace.hide(*secrets_of(self._order(row)))

    def close(self) -> None:
        self.db.close()

    # orders

    def add_order(self, *, run_id: str, order_id: str, kind: str, product_id: str, client_name: str, request_text: str,
                  world: World, virtual_now: str, model_gateway: dict[str, Any] | None) -> bool:
        """True when the order is new. The same order sent twice is one order."""
        now = time.time()
        is_new = self.db.execute(
            "insert or ignore into orders (run_id, order_id, kind, product_id, client_name, request_text, world,"
            " virtual_now, model_gateway, received_at, updated_at) values (?,?,?,?,?,?,?,?,?,?,?)",
            (run_id, order_id, kind, product_id, client_name, request_text, world.model_dump_json(), virtual_now,
             json.dumps(model_gateway) if model_gateway else None, now, now)).rowcount == 1
        if is_new:
            self.trace.hide(*secrets_of(self.order(run_id, order_id)))
            self.trace.write(product_id, "order.received", run_id=run_id, order_id=order_id, kind=kind, client_name=client_name,
                             request_text=request_text, virtual_now=virtual_now, has_model_gateway=bool(model_gateway))
        return is_new

    def order(self, run_id: str, order_id: str) -> Order:
        return self._order(self.db.execute(
            "select * from orders where run_id = ? and order_id = ?", (run_id, order_id)).fetchone())

    def latest_order(self, order_id: str) -> Order | None:
        """`order_status` sends no run id, so a repeated order id means the newest run."""
        row = self.db.execute("select * from orders where order_id = ? order by received_at desc, rowid desc limit 1",
                              (order_id,)).fetchone()
        return self._order(row) if row else None

    def unfinished_orders(self) -> list[Order]:
        rows = self.db.execute("select * from orders where state not in (?, ?) order by received_at, rowid", FINISHED)
        return [self._order(r) for r in rows]

    def set_order_state(self, order: Order, state: OrderState, stage: str, note: str) -> None:
        self.db.execute("update orders set state = ?, stage = ?, note = ?, updated_at = ? where run_id = ? and order_id = ?",
                        (state, stage, note, time.time(), order.run_id, order.order_id))
        self.trace.write(order.product_id, "order.state", order_id=order.order_id, state=state, stage=stage, note=note)

    def has_product(self, product_id: str) -> bool:
        return self.db.execute("select 1 from orders where product_id = ? and kind = 'new_product'",
                               (product_id,)).fetchone() is not None

    @staticmethod
    def _order(r: sqlite3.Row) -> Order:
        return Order(r["run_id"], r["order_id"], r["kind"], r["product_id"], r["client_name"], r["request_text"],
                     World.model_validate_json(r["world"]), r["virtual_now"],
                     json.loads(r["model_gateway"]) if r["model_gateway"] else None, r["state"], r["stage"], r["note"],
                     json.loads(r["release"]) if r["release"] else None)

    # stages and their money

    def begin_stage(self, order: Order, stage: str, harness: str, model: str, most_usd: float, caps: Caps) -> int:
        """Set the stage's highest possible cost aside before any of it is spent, or refuse to start."""
        self.db.execute("begin immediate")
        try:
            for whose, cap, where in (("order", caps.order_usd, (order.run_id, order.order_id)), ("run", caps.run_usd, (order.run_id,))):
                left = None if cap is None else round(cap - self._set_aside(*where), 6)
                if left is not None and most_usd > left:
                    raise OverBudget(f"{stage} may cost ${most_usd:.2f} and ${left:.2f} of this {whose}'s ${cap:.2f} is left")
            row = self.db.execute(
                "insert into stages (run_id, order_id, product_id, stage, harness, model, most_usd, started_at)"
                " values (?,?,?,?,?,?,?,?)",
                (order.run_id, order.order_id, order.product_id, stage, harness, model, most_usd, time.time())).lastrowid
            self.db.execute("commit")
        except BaseException:
            self.db.execute("rollback")
            raise
        self.trace.write(order.product_id, "stage.started", stage_id=row, order_id=order.order_id, stage=stage, harness=harness,
                         model=model, most_usd=most_usd)
        return row

    def finish_stage(self, order: Order, stage_id: int, work: StageWork) -> None:
        self.db.execute("update stages set finished_at = ?, outcome = ?, cost_usd = ?, tokens_in = ?, tokens_out = ?, commit_sha = ?,"
                        " note = ? where id = ?", (time.time(), work.outcome, work.cost_usd, work.tokens_in, work.tokens_out,
                                                   work.commit_sha, work.note, stage_id))
        self.trace.write(order.product_id, "stage.finished", stage_id=stage_id, **vars(work))

    def stages(self, run_id: str) -> list[dict[str, Any]]:
        return [dict(r) for r in self.db.execute("select * from stages where run_id = ? order by id", (run_id,))]

    def _set_aside(self, run_id: str, order_id: str | None = None) -> float:
        return self.db.execute("select coalesce(sum(coalesce(cost_usd, most_usd)), 0) from stages where run_id = ?"
                               " and (? is null or order_id = ?)", (run_id, order_id, order_id)).fetchone()[0]

    # releases

    def switch_live(self, order: Order, release: Release, url: str) -> None:
        """Point the product's traffic at this release, in one step: there is never a moment with two or none."""
        now = time.time()
        self.db.execute("begin immediate")
        try:
            self.db.execute("update releases set live = 0 where product_id = ?", (release["product_id"],))
            self.db.execute(
                "insert into releases (product_id, version, repo_url, commit_sha, notes, url, live, released_at, switched_at)"
                " values (?,?,?,?,?,?,1,?,?) on conflict (product_id, version) do update set live = 1, url = excluded.url",
                (release["product_id"], release["version"], release["repo_url"], release["commit_sha"], release["notes"],
                 url, now, now))
            self.db.execute("update orders set release = ?, updated_at = ? where run_id = ? and order_id = ?",
                            (json.dumps(release), now, order.run_id, order.order_id))
            self.db.execute("commit")
        except BaseException:
            self.db.execute("rollback")
            raise
        self.trace.write(release["product_id"], "release.live", order_id=order.order_id, **release_facts(release))

    def live_release(self, product_id: str) -> LiveRelease | None:
        row = self.db.execute("select version, url from releases where product_id = ? and live = 1", (product_id,)).fetchone()
        return LiveRelease(row["version"], row["url"]) if row else None

    # deliveries

    def add_delivery(self, product_id: str, request_id: str, kind: str, virtual_now: str, payload: dict[str, Any]) -> None:
        is_new = self.db.execute(
            "insert or ignore into deliveries (product_id, request_id, kind, virtual_now, payload, received_at) values (?,?,?,?,?,?)",
            (product_id, request_id, kind, virtual_now, json.dumps(payload), time.time())).rowcount == 1
        if is_new:
            self.trace.write(product_id, "delivery.received", request_id=request_id, kind=kind, virtual_now=virtual_now, payload=payload)
        else:
            self.trace.write(product_id, "delivery.repeated", request_id=request_id)

    def delivery(self, product_id: str, request_id: str) -> sqlite3.Row:
        return self.db.execute("select * from deliveries where product_id = ? and request_id = ?",
                               (product_id, request_id)).fetchone()

    def unfinished_deliveries(self) -> list[tuple[str, str]]:
        return [(r["product_id"], r["request_id"]) for r in self.db.execute(
            "select product_id, request_id from deliveries where outcome is null order by received_at, rowid")]

    def note_attempt(self, product_id: str, request_id: str, error: str | None) -> None:
        self.db.execute("update deliveries set attempts = attempts + 1, last_error = ? where product_id = ? and request_id = ?",
                        (error, product_id, request_id))
        if error:
            self.trace.write(product_id, "delivery.attempt_failed", request_id=request_id, error=error)

    def finish_delivery(self, product_id: str, request_id: str, outcome: Delivered) -> None:
        self.db.execute("update deliveries set outcome = ?, finished_at = ? where product_id = ? and request_id = ?"
                        " and outcome is null", (json.dumps(outcome), time.time(), product_id, request_id))
        self.trace.write(product_id, "delivery.finished", **outcome)

    def answer_once(self, product_id: str, request_id: str, answer: Delivered) -> Delivered:
        """Keep the first answer, whoever wrote it, and return that one."""
        is_first = self.db.execute(
            "update deliveries set answer = ?, answered_at = ? where product_id = ? and request_id = ? and answer is null",
            (json.dumps(answer), time.time(), product_id, request_id)).rowcount == 1
        if is_first:
            self.trace.write(product_id, "delivery.answered", **answer)
        return json.loads(self.delivery(product_id, request_id)["answer"])


def secrets_of(order: Order) -> list[str]:
    keys = [v for k, v in (order.model_gateway or {}).items() if isinstance(v, str) and ("key" in k or "token" in k)]
    return [order.world.factory_token, order.world.app_token, *keys]


def release_facts(release: Release) -> dict[str, str]:
    return {k: release[k] for k in ("version", "repo_url", "commit_sha", "notes")}
