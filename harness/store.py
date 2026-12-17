import json
import sqlite3
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .contract import Delivered, OrderState, Release, World
from .mold import Answered, Mold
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
  outcome text, cost_usd real, tokens_in integer, tokens_out integer, commit_sha text, note text, spent_usd real);
create table if not exists questions (
  run_id text not null, order_id text not null, number integer not null, persona_id text not null, question text not null,
  why text not null, answer text not null, refused integer not null, subject text not null, asked_at real not null,
  primary key (run_id, order_id, number));
create table if not exists molds (
  run_id text not null, order_id text not null, product_id text not null, version integer not null, mold text not null,
  written_at real not null, primary key (run_id, order_id));
create table if not exists kept (
  run_id text not null, order_id text not null, name text not null, body text not null, primary key (run_id, order_id, name));
create table if not exists releases (
  product_id text not null, version text not null, repo_url text not null, commit_sha text not null, notes text not null,
  url text not null, live integer not null default 0, released_at real not null, switched_at real,
  run_id text not null, order_id text not null, primary key (product_id, run_id, order_id));
create unique index if not exists one_live_release on releases (product_id) where live = 1;
create table if not exists deliveries (
  product_id text not null, request_id text not null, kind text not null, virtual_now text not null,
  payload text not null, received_at real not null, first_answer text, answered_at real, final_outcome text, finished_at real,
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
    order_usd: float = 1.0
    run_usd: float | None = None
    raised: dict[str, float] = field(default_factory=dict)

    def of(self, order: Order) -> float:
        """A person may raise the limit of one order. The others keep theirs."""
        return self.raised.get(order.order_id, self.order_usd)


class OverBudget(Exception):
    pass


@dataclass
class StageWork:
    outcome: str = "passed"
    cost_usd: float | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    commit_sha: str = ""
    note: str = ""
    stage_id: int = 0


@dataclass(frozen=True)
class LiveRelease:
    version: str
    url: str
    run_id: str = ""
    order_id: str = ""


class Store:
    def __init__(self, path: Path | str, traces: Path | None = None):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.trace = Trace(traces)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma journal_mode = wal")
        self.db.executescript(SCHEMA)
        if "spent_usd" not in [c["name"] for c in self.db.execute("pragma table_info(stages)")]:
            self.db.execute("alter table stages add column spent_usd real")
        for row in self.db.execute("select * from orders"):
            self.trace.hide(*secrets_of(self._order(row)))

    def close(self) -> None:
        self.db.close()

    def add_order(self, *, run_id: str, order_id: str, kind: str, product_id: str, client_name: str, request_text: str,
                  world: World, virtual_now: str, model_gateway: dict[str, Any] | None) -> bool:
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

    def product_of_run(self, run_id: str | None) -> str | None:
        row = self.db.execute("select product_id from orders where kind = 'new_product' and (? is null or run_id = ?)"
                              " order by received_at desc, rowid desc limit 1", (run_id, run_id)).fetchone()
        return row["product_id"] if row else None

    def webhook_secrets(self) -> list[tuple[str, str]]:
        """The run and its secret, newest first. Each order brings the secret that signs its own events."""
        rows = self.db.execute("select run_id, world from orders order by received_at desc, rowid desc limit 20")
        found = [(r["run_id"], (World.model_validate_json(r["world"]).model_extra or {}).get("webhook_secret")) for r in rows]
        return [(run_id, secret) for run_id, secret in found if isinstance(secret, str) and secret]

    @staticmethod
    def _order(r: sqlite3.Row) -> Order:
        return Order(r["run_id"], r["order_id"], r["kind"], r["product_id"], r["client_name"], r["request_text"],
                     World.model_validate_json(r["world"]), r["virtual_now"],
                     json.loads(r["model_gateway"]) if r["model_gateway"] else None, r["state"], r["stage"], r["note"],
                     json.loads(r["release"]) if r["release"] else None)

    def begin_stage(self, order: Order, stage: str, harness: str, model: str, most_usd: float, caps: Caps) -> int:
        self.db.execute("begin immediate")
        try:
            for whose, cap, where in (("order", caps.of(order), (order.run_id, order.order_id)), ("run", caps.run_usd, (order.run_id,))):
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

    def left_usd(self, order: Order, caps: Caps) -> float:
        left = [cap - self._set_aside(*where) for cap, where in ((caps.of(order), (order.run_id, order.order_id)), (caps.run_usd, (order.run_id,)))
                if cap is not None]
        return max(0.0, min(left, default=float("inf")))

    def note_spent(self, stage_id: int, usd: float) -> None:
        self.db.execute("update stages set spent_usd = ? where id = ?", (round(usd, 6), stage_id))

    def finish_stage(self, order: Order, work: StageWork) -> None:
        self.db.execute("update stages set finished_at = ?, outcome = ?, cost_usd = coalesce(?, spent_usd), tokens_in = ?, tokens_out = ?, commit_sha = ?,"
                        " note = ? where id = ?", (time.time(), work.outcome, work.cost_usd, work.tokens_in, work.tokens_out,
                                                   work.commit_sha, work.note, work.stage_id))
        self.trace.write(order.product_id, "stage.finished", **vars(work))

    def close_interrupted(self) -> None:
        """A stage that the last process never ended has cost what it had noted, with the call it was in at its highest price."""
        self.db.execute("update stages set finished_at = ?, outcome = 'failed', cost_usd = coalesce(spent_usd, most_usd), note = 'stopped by a restart' where finished_at is null",
                        (time.time(),))

    def stages(self, run_id: str) -> list[dict[str, Any]]:
        return [dict(r) for r in self.db.execute("select * from stages where run_id = ? order by id", (run_id,))]

    def _set_aside(self, run_id: str, order_id: str | None = None) -> float:
        return self.db.execute("select coalesce(sum(coalesce(cost_usd, most_usd)), 0) from stages where run_id = ?"
                               " and (? is null or order_id = ?)", (run_id, order_id, order_id)).fetchone()[0]

    def add_answer(self, order: Order, answered: Answered) -> None:
        self.db.execute("insert into questions (run_id, order_id, number, persona_id, question, why, answer, refused, subject, asked_at)"
                        " values (?,?,?,?,?,?,?,?,?,?)", (order.run_id, order.order_id, answered.number, answered.persona_id, answered.question,
                                                        answered.why, answered.answer, answered.refused, answered.subject, time.time()))
        self.trace.write(order.product_id, "question.asked", order_id=order.order_id, **vars(answered))

    def answers(self, order: Order) -> list[Answered]:
        rows = self.db.execute("select * from questions where run_id = ? and order_id = ? order by number", (order.run_id, order.order_id))
        return [Answered(r["number"], r["persona_id"], r["question"], r["why"], r["answer"], bool(r["refused"]), r["subject"]) for r in rows]

    def add_mold(self, order: Order, mold: Mold) -> None:
        self.db.execute("insert into molds (run_id, order_id, product_id, version, mold, written_at) values (?,?,?,?,?,?)",
                        (order.run_id, order.order_id, order.product_id, mold.version, mold.model_dump_json(), time.time()))
        self.trace.write(order.product_id, "mold.written", order_id=order.order_id, version=mold.version, statements=len(mold.statements),
                         defaults=sum(s.is_default for s in mold.statements), unused=len(mold.unused))

    def mold(self, order: Order) -> Mold | None:
        row = self.db.execute("select mold from molds where run_id = ? and order_id = ?", (order.run_id, order.order_id)).fetchone()
        return Mold.model_validate_json(row["mold"]) if row else None

    def newest_mold(self, product_id: str, but_of: Order) -> Mold | None:
        row = self.db.execute("select mold from molds where product_id = ? and not (run_id = ? and order_id = ?) order by version desc, written_at desc"
                              " limit 1", (product_id, but_of.run_id, but_of.order_id)).fetchone()
        return Mold.model_validate_json(row["mold"]) if row else None

    def keep(self, order: Order, name: str, body: Any) -> None:
        self.db.execute("insert or replace into kept (run_id, order_id, name, body) values (?,?,?,?)",
                        (order.run_id, order.order_id, name, json.dumps(body, ensure_ascii=False)))

    def kept(self, order: Order, name: str) -> Any:
        row = self.db.execute("select body from kept where run_id = ? and order_id = ? and name = ?", (order.run_id, order.order_id, name)).fetchone()
        return json.loads(row["body"]) if row else None

    def kept_before(self, order: Order, name: str) -> Any:
        """What the newest other order of the same product kept under this name."""
        others = [o for o in self.orders_of(order.product_id) if (o.run_id, o.order_id) != (order.run_id, order.order_id)]
        return next((body for o in reversed(others) if (body := self.kept(o, name)) is not None), None)

    def move_release(self, product_id: str, version: str, url: str) -> None:
        self.db.execute("update releases set url = ? where product_id = ? and version = ?", (url, product_id, version))

    def switch_live(self, order: Order, release: Release, url: str) -> None:
        now = time.time()
        self.db.execute("begin immediate")
        try:
            self.db.execute("update releases set live = 0 where product_id = ?", (release["product_id"],))
            self.db.execute(
                "insert into releases (product_id, version, repo_url, commit_sha, notes, url, live, released_at, switched_at, run_id, order_id)"
                " values (?,?,?,?,?,?,1,?,?,?,?) on conflict (product_id, run_id, order_id) do update set live = 1, url = excluded.url,"
                " version = excluded.version, commit_sha = excluded.commit_sha, notes = excluded.notes",
                (release["product_id"], release["version"], release["repo_url"], release["commit_sha"], release["notes"],
                 url, now, now, order.run_id, order.order_id))
            self.db.execute("update releases set url = ? where product_id = ? and version = ?", (url, release["product_id"], release["version"]))
            self.db.execute("update orders set release = ?, updated_at = ? where run_id = ? and order_id = ?",
                            (json.dumps(release), now, order.run_id, order.order_id))
            self.db.execute("commit")
        except BaseException:
            self.db.execute("rollback")
            raise
        self.trace.write(release["product_id"], "release.live", order_id=order.order_id, **release_facts(release))

    def live_release(self, product_id: str) -> LiveRelease | None:
        return next((r for r, live in self._releases(product_id) if live), None)

    def releases(self, product_id: str) -> list[LiveRelease]:
        return [r for r, _ in self._releases(product_id)]

    def released(self, product_id: str) -> list[dict[str, str]]:
        return [dict(r) for r in self.db.execute("select version, commit_sha, repo_url, run_id, order_id from releases where product_id = ? order by released_at, rowid", (product_id,))]

    def repository_is_at(self, product_id: str, url: str) -> None:
        self.db.execute("update releases set repo_url = ? where product_id = ?", (url, product_id))

    def products_ordered(self) -> list[str]:
        return [r["product_id"] for r in self.db.execute("select product_id from orders where kind = 'new_product' order by received_at, rowid")]

    def _releases(self, product_id: str) -> list[tuple[LiveRelease, bool]]:
        rows = self.db.execute("select * from releases where product_id = ? order by released_at, rowid", (product_id,))
        return [(LiveRelease(r["version"], r["url"], r["run_id"], r["order_id"]), bool(r["live"])) for r in rows]

    def orders_of(self, product_id: str) -> list[Order]:
        return [self._order(r) for r in self.db.execute("select * from orders where product_id = ? order by received_at, rowid", (product_id,))]

    def release_for(self, product_id: str, virtual_now: str) -> LiveRelease | None:
        """The release whose rules hold at that moment. None while the order that brought those rules is still being built."""
        made = {(r.run_id, r.order_id): r for r in self.releases(product_id)}
        return next((made[key] for o in self._orders_since(product_id, virtual_now) if (key := (o.run_id, o.order_id)) in made), None)

    def rules_never_came(self, product_id: str, virtual_now: str) -> bool:
        """True when every order that could have brought the rules of that moment has failed."""
        return all(o.state == "failed" for o in self._orders_since(product_id, virtual_now))

    def _orders_since(self, product_id: str, virtual_now: str) -> list[Order]:
        """The order whose rules hold at that moment, and those after it."""
        orders = self.orders_of(product_id)
        begun = [i for i, o in enumerate(orders) if i == 0 or moment(o.virtual_now) <= moment(virtual_now)]
        return orders[begun[-1]:] if begun else []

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
            "select product_id, request_id from deliveries where final_outcome is null order by received_at, rowid")]

    def note_attempt(self, product_id: str, request_id: str, error: str | None) -> None:
        self.db.execute("update deliveries set attempts = attempts + 1, last_error = ? where product_id = ? and request_id = ?",
                        (error, product_id, request_id))
        if error:
            self.trace.write(product_id, "delivery.attempt_failed", request_id=request_id, error=error)

    def note_waiting(self, product_id: str, request_id: str, waits_for: str) -> None:
        self.db.execute("update deliveries set last_error = ? where product_id = ? and request_id = ?", (waits_for, product_id, request_id))
        self.trace.write(product_id, "delivery.waits", request_id=request_id, waits_for=waits_for)

    def finish_delivery(self, product_id: str, request_id: str, final_outcome: Delivered) -> None:
        self.db.execute("update deliveries set final_outcome = ?, finished_at = ? where product_id = ? and request_id = ?"
                        " and final_outcome is null", (json.dumps(final_outcome), time.time(), product_id, request_id))
        self.trace.write(product_id, "delivery.finished", **final_outcome)

    def answer_once(self, product_id: str, request_id: str, answer: Delivered) -> Delivered:
        is_first = self.db.execute(
            "update deliveries set first_answer = ?, answered_at = ? where product_id = ? and request_id = ? and first_answer is null",
            (json.dumps(answer), time.time(), product_id, request_id)).rowcount == 1
        if is_first:
            self.trace.write(product_id, "delivery.answered", **answer)
        return json.loads(self.delivery(product_id, request_id)["first_answer"])


def moment(text: str) -> datetime:
    at = datetime.fromisoformat(text)
    return at if at.tzinfo else at.replace(tzinfo=UTC)


def secrets_of(order: Order) -> list[str]:
    keys = [v for k, v in (order.model_gateway or {}).items() if isinstance(v, str) and ("key" in k or "token" in k)]
    return [order.world.factory_token, order.world.app_token, *keys]


def release_facts(release: Release) -> dict[str, str]:
    return {k: release[k] for k in ("version", "repo_url", "commit_sha", "notes")}
