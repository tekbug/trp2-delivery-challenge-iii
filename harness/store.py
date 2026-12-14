"""What must survive a restart: orders, releases and deliveries, in one SQLite file.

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

SCHEMA = """
create table if not exists orders (
  run_id text not null, order_id text not null, kind text not null, product_id text not null,
  client_name text not null, request_text text not null, world text not null, virtual_now text not null,
  model_gateway text, state text not null default 'queued', stage text not null default '', note text not null default '',
  release text, received_at real not null, updated_at real not null,
  primary key (run_id, order_id));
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
class LiveRelease:
    version: str
    url: str


class Store:
    def __init__(self, path: Path | str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma journal_mode = wal")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # orders

    def add_order(self, *, run_id: str, order_id: str, kind: str, product_id: str, client_name: str, request_text: str,
                  world: World, virtual_now: str, model_gateway: dict[str, Any] | None) -> bool:
        """True when the order is new. The same order sent twice is one order."""
        now = time.time()
        return self.db.execute(
            "insert or ignore into orders (run_id, order_id, kind, product_id, client_name, request_text, world,"
            " virtual_now, model_gateway, received_at, updated_at) values (?,?,?,?,?,?,?,?,?,?,?)",
            (run_id, order_id, kind, product_id, client_name, request_text, world.model_dump_json(), virtual_now,
             json.dumps(model_gateway) if model_gateway else None, now, now)).rowcount == 1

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

    def has_product(self, product_id: str) -> bool:
        return self.db.execute("select 1 from orders where product_id = ? and kind = 'new_product'",
                               (product_id,)).fetchone() is not None

    @staticmethod
    def _order(r: sqlite3.Row) -> Order:
        return Order(r["run_id"], r["order_id"], r["kind"], r["product_id"], r["client_name"], r["request_text"],
                     World.model_validate_json(r["world"]), r["virtual_now"],
                     json.loads(r["model_gateway"]) if r["model_gateway"] else None, r["state"], r["stage"], r["note"],
                     json.loads(r["release"]) if r["release"] else None)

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

    def live_release(self, product_id: str) -> LiveRelease | None:
        row = self.db.execute("select version, url from releases where product_id = ? and live = 1", (product_id,)).fetchone()
        return LiveRelease(row["version"], row["url"]) if row else None

    # deliveries

    def add_delivery(self, product_id: str, request_id: str, kind: str, virtual_now: str, payload: dict[str, Any]) -> None:
        self.db.execute("insert or ignore into deliveries (product_id, request_id, kind, virtual_now, payload, received_at)"
                        " values (?,?,?,?,?,?)",
                        (product_id, request_id, kind, virtual_now, json.dumps(payload), time.time()))

    def delivery(self, product_id: str, request_id: str) -> sqlite3.Row:
        return self.db.execute("select * from deliveries where product_id = ? and request_id = ?",
                               (product_id, request_id)).fetchone()

    def unfinished_deliveries(self) -> list[tuple[str, str]]:
        return [(r["product_id"], r["request_id"]) for r in self.db.execute(
            "select product_id, request_id from deliveries where outcome is null order by received_at, rowid")]

    def note_attempt(self, product_id: str, request_id: str, error: str | None) -> None:
        self.db.execute("update deliveries set attempts = attempts + 1, last_error = ? where product_id = ? and request_id = ?",
                        (error, product_id, request_id))

    def finish_delivery(self, product_id: str, request_id: str, outcome: Delivered) -> None:
        self.db.execute("update deliveries set outcome = ?, finished_at = ? where product_id = ? and request_id = ?"
                        " and outcome is null", (json.dumps(outcome), time.time(), product_id, request_id))

    def answer_once(self, product_id: str, request_id: str, answer: Delivered) -> Delivered:
        """Keep the first answer, whoever wrote it, and return that one."""
        self.db.execute("update deliveries set answer = ?, answered_at = ? where product_id = ? and request_id = ?"
                        " and answer is null", (json.dumps(answer), time.time(), product_id, request_id))
        return json.loads(self.delivery(product_id, request_id)["answer"])
