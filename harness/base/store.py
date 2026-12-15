import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

SCHEMA = """
create table if not exists deliveries (
  request_id text primary key,
  kind text not null,
  virtual_now text not null,
  payload text not null,
  version text not null,
  received_at real not null,
  status text,
  summary text,
  finished_at real
);
create table if not exists actions (
  action_key text primary key,
  tool text not null,
  args_json text not null,
  request_id text not null,
  version text not null,
  state text not null,
  owner_id text not null,
  result_json text,
  error text,
  attempts integer not null default 1,
  created_at real not null,
  updated_at real not null
);
create table if not exists steps (
  id integer primary key,
  request_id text not null,
  version text not null,
  step text not null,
  detail_json text not null,
  at real not null
);
create table if not exists state (
  namespace text not null,
  item_key text not null,
  value_json text not null,
  policy_version text not null,
  updated_at real not null,
  primary key (namespace, item_key)
);
"""
NEWS = "(kind like '%.decided' or kind like '%.settled')"


class ActionConflictError(Exception):
    pass


@dataclass(frozen=True)
class ActionClaim:
    state: Literal["run", "done", "busy"]
    result: Any = None


@dataclass(frozen=True)
class SavedState:
    value: Any
    policy_version: str
    updated_at: float


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class ProductStore:
    def __init__(self, path: Path | str, *, trace_path: Path | str | None = None):
        db_path = Path(path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.path = db_path
        self.trace_path = Path(trace_path) if trace_path else None
        if self.trace_path:
            self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        self._secrets: list[str] = []
        self.db = sqlite3.connect(db_path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma journal_mode = wal")
        self.db.execute("pragma busy_timeout = 10000")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    def hide(self, *secrets: str) -> None:
        for secret in secrets:
            if secret and secret not in self._secrets:
                self._secrets.append(secret)

    def redact(self, text: str) -> str:
        for secret in self._secrets:
            text = text.replace(secret, "[hidden]")
        return text

    def ping(self) -> bool:
        try:
            row = self.db.execute("select 1").fetchone()
            return row is not None and row[0] == 1
        except sqlite3.Error:
            return False

    def record_delivery(self, request_id: str, kind: str, virtual_now: str, payload: dict[str, Any], version: str) -> bool:
        now = time.time()
        return self.db.execute(
            "insert or ignore into deliveries (request_id, kind, virtual_now, payload, version, received_at)"
            " values (?,?,?,?,?,?)",
            (request_id, kind, virtual_now, canonical_json(payload), version, now),
        ).rowcount == 1

    def finished_delivery(self, request_id: str) -> dict[str, str] | None:
        row = self.db.execute("select status, summary from deliveries where request_id = ?", (request_id,)).fetchone()
        if row is None or row["status"] is None:
            return None
        return {"status": row["status"], "summary": row["summary"] or ""}

    def begun_by(self, key: str, value: Any) -> str | None:
        """The version that first met this item: in a request, in what a service answered, or in what was saved."""
        has, said = self._says(key, value)
        found = [self.db.execute(f"select version, {at} as at from {table} where {has.format(text)} order by at limit 1", said).fetchone()
                 for table, text, at in ((f"(select * from deliveries where not {NEWS})", "payload", "received_at"), ("actions", "args_json", "created_at"),
                                         ("actions", "coalesce(result_json, '')", "updated_at"))]
        found.append(self.db.execute("select policy_version as version, updated_at as at from state where item_key = ? and policy_version != ''"
                                     " order by at limit 1", (str(value),)).fetchone())
        return min((r for r in found if r), key=lambda r: r["at"], default={"version": None})["version"]

    def may_still_come(self, key: str, value: Any) -> bool:
        """News about an item can be here before the request that made the item has ended, or even before the app has heard of it."""
        has, said = self._says(key, value)
        made = self.db.execute("select d.status from actions a join deliveries d using (request_id)"
                               f" where {has.format('coalesce(a.result_json, char(0))')} order by a.updated_at limit 1", said).fetchone()
        if made:
            return made["status"] is None
        return self.begun_by(key, value) is None and self.db.execute(f"select 1 from deliveries where status is null and not {NEWS}").fetchone() is not None

    @staticmethod
    def _says(key: str, value: Any) -> tuple[str, list[str]]:
        said = [json.dumps(value, ensure_ascii=False)] if isinstance(value, str) else [f'"{k}":{json.dumps(value)}{end}' for k in (key, "id") for end in ",}"]
        return "(" + " or ".join(["instr({0}, ?) > 0"] * len(said)) + ")", said

    def finished_like(self, kind: str, payload: dict[str, Any]) -> dict[str, str] | None:
        row = self.db.execute("select status, summary from deliveries where kind = ? and payload = ? and status in ('handled', 'deferred')"
                              " order by finished_at limit 1", (kind, canonical_json(payload))).fetchone()
        return {"status": row["status"], "summary": row["summary"] or ""} if row else None

    def finish_delivery(self, request_id: str, status: str, summary: str, version: str) -> dict[str, str]:
        now = time.time()
        clean_summary = self.redact(summary)
        self.db.execute(
            "update deliveries set status = ?, summary = ?, version = ?, finished_at = ?"
            " where request_id = ? and status is null",
            (status, clean_summary, version, now, request_id),
        )
        row = self.db.execute("select status, summary from deliveries where request_id = ?", (request_id,)).fetchone()
        return {"status": row["status"], "summary": row["summary"] or ""}

    def begin_action(self, action_key: str, tool: str, args: dict[str, Any], *, request_id: str, version: str,
                     owner_id: str, stale_after_s: float = 30.0) -> ActionClaim:
        args_text = canonical_json(args)
        now = time.time()
        self.db.execute("begin immediate")
        try:
            row = self.db.execute("select * from actions where action_key = ?", (action_key,)).fetchone()
            if row is None:
                self.db.execute(
                    "insert into actions (action_key, tool, args_json, request_id, version, state, owner_id,"
                    " attempts, created_at, updated_at) values (?,?,?,?,?,'pending',?,1,?,?)",
                    (action_key, tool, args_text, request_id, version, owner_id, now, now),
                )
                self.db.execute("commit")
                return ActionClaim("run")
            if row["tool"] != tool or row["args_json"] != args_text:
                self.db.execute("rollback")
                raise ActionConflictError(
                    f"action key {action_key!r} already belongs to {row['tool']} with different arguments"
                )
            if row["state"] == "done":
                self.db.execute("commit")
                return ActionClaim("done", json.loads(row["result_json"]))
            if row["state"] == "pending" and row["owner_id"] != owner_id and (now - row["updated_at"]) < stale_after_s:
                self.db.execute("commit")
                return ActionClaim("busy")
            self.db.execute(
                "update actions set state = 'pending', owner_id = ?, version = ?, attempts = attempts + 1,"
                " updated_at = ? where action_key = ?",
                (owner_id, version, now, action_key),
            )
            self.db.execute("commit")
            return ActionClaim("run")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("rollback")
            raise

    def finish_action(self, action_key: str, result: Any) -> None:
        self.db.execute(
            "update actions set state = 'done', result_json = ?, error = null, updated_at = ? where action_key = ?",
            (canonical_json(result), time.time(), action_key),
        )

    def fail_action(self, action_key: str, error: str) -> None:
        self.db.execute(
            "update actions set state = 'failed', error = ?, updated_at = ? where action_key = ? and state != 'done'",
            (self.redact(error), time.time(), action_key),
        )

    def save_state(self, namespace: str, item_key: str, value: Any, *, policy_version: str = "") -> None:
        now = time.time()
        self.db.execute(
            "insert into state (namespace, item_key, value_json, policy_version, updated_at) values (?,?,?,?,?)"
            " on conflict (namespace, item_key) do update set value_json = excluded.value_json,"
            " policy_version = excluded.policy_version, updated_at = excluded.updated_at",
            (namespace, item_key, json.dumps(value, ensure_ascii=False), policy_version, now),
        )

    def load_state(self, namespace: str, item_key: str) -> SavedState | None:
        row = self.db.execute(
            "select value_json, policy_version, updated_at from state where namespace = ? and item_key = ?",
            (namespace, item_key),
        ).fetchone()
        if row is None:
            return None
        return SavedState(json.loads(row["value_json"]), row["policy_version"], row["updated_at"])

    def delete_state(self, namespace: str, item_key: str) -> None:
        self.db.execute("delete from state where namespace = ? and item_key = ?", (namespace, item_key))

    def claim_once(self, namespace: str, item_key: str, value: Any = True, *, policy_version: str = "") -> bool:
        return self.db.execute(
            "insert or ignore into state (namespace, item_key, value_json, policy_version, updated_at)"
            " values (?,?,?,?,?)",
            (namespace, item_key, json.dumps(value, ensure_ascii=False), policy_version, time.time()),
        ).rowcount == 1

    def record_step(self, request_id: str, version: str, step: str, detail: dict[str, Any] | None = None) -> None:
        now = time.time()
        payload = self.redact(json.dumps(detail or {}, ensure_ascii=False))
        self.db.execute(
            "insert into steps (request_id, version, step, detail_json, at) values (?,?,?,?,?)",
            (request_id, version, step, payload, now),
        )
        if self.trace_path:
            line = self.redact(json.dumps(
                {"at": round(now, 3), "request_id": request_id, "version": version, "step": step,
                 "detail": json.loads(payload)},
                ensure_ascii=False,
            ))
            with self.trace_path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    def steps(self, request_id: str | None = None) -> list[dict[str, Any]]:
        if request_id is None:
            rows = self.db.execute("select * from steps order by id")
        else:
            rows = self.db.execute("select * from steps where request_id = ? order by id", (request_id,))
        return [{**dict(r), "detail": json.loads(r["detail_json"])} for r in rows]

    def actions(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.db.execute("select * from actions order by created_at, action_key")]

    def deliveries(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.db.execute("select * from deliveries order by received_at, request_id")]
