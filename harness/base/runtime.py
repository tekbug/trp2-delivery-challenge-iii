import asyncio
import hashlib
import os
import re
import time
import uuid
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Literal, Protocol

from .store import ProductStore, SavedState, canonical_json

DeliveryStatus = Literal["handled", "deferred", "rejected"]
VALID_STATUSES: frozenset[str] = frozenset({"handled", "deferred", "rejected"})
CENT = Decimal("0.01")
HAPPENS_ONCE = (".created", ".decided", ".settled")
FACTS = "base.facts"
WITH_A_PERSON = "base.with_a_person"
LONGEST_ANSWER_KEPT = 4000  # characters of JSON. The harness learns from what the services answered the live app.

TRANSIENT_CODES = re.compile(r"\b(?:429|500|502|503|504)\b")
PERMANENT_CODES = re.compile(r"\b(?:400|401|403|404|409|422)\b")
TRANSIENT_PHRASES = (
    "internal server error",
    "unavailable",
    "rate limit",
    "bad gateway",
    "gateway timeout",
    "too many requests",
    "try again",
    "timed out",
    "connection closed",
    "timeout",
    "connection reset",
    "connection refused",
)


class UnsafeActionKeyError(ValueError):
    pass


class WorldCallError(Exception):
    pass


class TransientWorldError(WorldCallError):
    pass


class PermanentWorldError(WorldCallError):
    pass


class TokenExpiredError(PermanentWorldError):
    """The world rejected the run's token (HTTP 401/403): stop calling immediately so finished runs add no load."""
    pass


@dataclass(frozen=True)
class Reply:
    status: DeliveryStatus
    summary: str = ""


@dataclass(frozen=True)
class ExtractionResult:
    facts: dict[str, Any]
    model: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 6
    first_pause_s: float = 0.25
    longest_pause_s: float = 4.0
    give_up_after_s: float = 60.0
    busy_pause_s: float = 0.05
    stale_after_s: float = 30.0
    wait_for_item_s: float = 180.0
    item_pause_s: float = 0.1


class WorldTools(Protocol):
    async def call(self, tool: str, **args: Any) -> Any: ...


class FactReader(Protocol):
    async def extract(self, *, schema_name: str, schema: dict[str, Any], instructions: str,
                      untrusted_text: str) -> ExtractionResult: ...


DeliveryHandler = Callable[["DeliveryContext"], Awaitable[Reply]]


def is_transient_error(message: str) -> bool:
    lower = message.lower().replace("_", " ")
    if TRANSIENT_CODES.search(lower):
        return True
    if PERMANENT_CODES.search(lower):
        return False
    return any(phrase in lower for phrase in TRANSIENT_PHRASES)


def action_key(*parts: object) -> str:
    if not parts:
        raise UnsafeActionKeyError("an action key needs at least one part")
    cleaned: list[str] = []
    for part in parts:
        text = str(part).strip()
        if not text:
            raise UnsafeActionKeyError("action key parts must not be empty")
        cleaned.append(text.replace("%", "%25").replace("/", "%2F"))
    return "/".join(cleaned)


def parse_virtual_now(virtual_now: str) -> datetime:
    return datetime.fromisoformat(virtual_now)


def _as_date(value: str | date | datetime) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.fromisoformat(value).date()


def days_between(earlier: str | date | datetime, later: str | date | datetime) -> int:
    return (_as_date(later) - _as_date(earlier)).days


def round_money(value: Decimal | int | float | str) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def round_whole(value: Decimal | int | float | str) -> int:
    return int(Decimal(str(value)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _uses_request_id(key: str, request_id: str) -> bool:
    if not request_id:
        return False
    encoded = request_id.replace("%", "%25").replace("/", "%2F")
    return key == request_id or key == encoded or request_id in key.split("/") or encoded in key.split("/")


class DeliveryContext:
    def __init__(self, *, runtime: "ProductRuntime", request_id: str, kind: str, virtual_now: str,
                 payload: dict[str, Any]):
        self._runtime = runtime
        self.request_id = request_id
        self.kind = kind
        self.virtual_now = virtual_now
        self.payload = payload
        self.version = runtime.version

    def virtual_datetime(self) -> datetime:
        return parse_virtual_now(self.virtual_now)

    def virtual_date(self) -> date:
        return parse_virtual_now(self.virtual_now).date()

    def record(self, step: str, **detail: Any) -> None:
        self._runtime.store.record_step(self.request_id, self.version, step, detail)

    async def read(self, tool: str, **args: Any) -> Any:
        self.record("world.read", tool=tool)
        try:
            answer = await self._call_with_retry(tool, args)
        except PermanentWorldError as exc:
            self.record("world.refused", tool=tool, args=args, error=str(exc))
            raise
        self._heard(tool, args, answer)
        return answer

    def _heard(self, tool: str, args: dict[str, Any], answer: Any) -> None:
        if len(canonical_json(answer)) <= LONGEST_ANSWER_KEPT:
            self.record("world.answered", tool=tool, args=args, output=answer)

    async def act(self, key: str, tool: str, **args: Any) -> Any:
        if not isinstance(key, str) or not key.strip():
            raise UnsafeActionKeyError("an action key must be a non-empty string")
        names_a_record = any(name.endswith("_id") and value == self.request_id for name, value in self.payload.items())
        if _uses_request_id(key, self.request_id) and not names_a_record:
            raise UnsafeActionKeyError(
                f"action key {key!r} uses request_id; derive keys from business entity, item and action instead"
            )
        if "idempotency_key" in args and args["idempotency_key"] != key:
            raise UnsafeActionKeyError("do not pass a different idempotency_key than the action key")
        call_args = {k: v for k, v in args.items() if k != "idempotency_key"}
        lock = self._runtime.action_lock(key)
        deadline = time.monotonic() + self._runtime.retry.give_up_after_s
        async with lock:
            while True:
                claim = self._runtime.store.begin_action(
                    key, tool, call_args, request_id=self.request_id, version=self.version,
                    owner_id=self._runtime.owner_id, stale_after_s=self._runtime.retry.stale_after_s,
                )
                if claim.state == "done":
                    self.record("action.reused", action_key=key, tool=tool)
                    return claim.result
                if claim.state == "busy":
                    if time.monotonic() >= deadline:
                        raise TransientWorldError(f"action {key!r} stayed busy in another process")
                    await asyncio.sleep(self._runtime.retry.busy_pause_s)
                    continue
                self.record("action.started", action_key=key, tool=tool)
                try:
                    result = await self._call_with_retry(tool, {**call_args, "idempotency_key": key})
                except BaseException as exc:
                    self._runtime.store.fail_action(key, str(exc))
                    self.record("action.failed", action_key=key, tool=tool, error=str(exc))
                    if isinstance(exc, PermanentWorldError):
                        self.record("world.refused", tool=tool, args=call_args, error=str(exc))
                    raise
                self._runtime.store.finish_action(key, result)
                self.record("action.done", action_key=key, tool=tool)
                self._heard(tool, call_args, result)
                return result

    def save_state(self, namespace: str, item_key: str, value: Any, *, policy_version: str | None = None) -> None:
        chosen = self.version if policy_version is None else policy_version
        self._runtime.store.save_state(namespace, item_key, value, policy_version=chosen)
        self.record("state.saved", namespace=namespace, item_key=item_key, policy_version=chosen)

    def load_state(self, namespace: str, item_key: str) -> SavedState | None:
        return self._runtime.store.load_state(namespace, item_key)

    def delete_state(self, namespace: str, item_key: str) -> None:
        self._runtime.store.delete_state(namespace, item_key)
        self.record("state.deleted", namespace=namespace, item_key=item_key)

    def claim_once(self, namespace: str, item_key: str, value: Any = True) -> bool:
        claimed = self._runtime.store.claim_once(namespace, item_key, value, policy_version=self.version)
        self.record("event.claimed" if claimed else "event.duplicate", namespace=namespace, item_key=item_key)
        return claimed

    async def extract(self, schema_name: str, schema: dict[str, Any], instructions: str,
                      untrusted_text: str) -> dict[str, Any]:
        if self._runtime.reader is None:
            raise RuntimeError("no fact reader is configured on this product")
        asked = hashlib.sha256(canonical_json([schema_name, schema, instructions, untrusted_text]).encode()).hexdigest()
        if known := self.load_state(FACTS, asked):
            self.record("reader.reused", schema=schema_name)
            return known.value
        result = await self._runtime.reader.extract(
            schema_name=schema_name, schema=schema, instructions=instructions, untrusted_text=untrusted_text,
        )
        self.record("reader.extracted", schema=schema_name, model=result.model, tokens_in=result.tokens_in,
                    tokens_out=result.tokens_out, cost_usd=result.cost_usd, facts=result.facts)
        self._runtime.store.save_state(FACTS, asked, result.facts, policy_version=self.version)
        return result.facts

    async def _call_with_retry(self, tool: str, args: dict[str, Any]) -> Any:
        policy = self._runtime.retry
        deadline = time.monotonic() + policy.give_up_after_s
        pause = policy.first_pause_s
        for attempt in range(1, policy.max_attempts + 1):
            try:
                return await self._runtime.world.call(tool, **args)
            except PermanentWorldError:
                raise
            except TransientWorldError as exc:
                last_error: Exception = exc
            except WorldCallError as exc:
                if not is_transient_error(str(exc)):
                    raise PermanentWorldError(str(exc)) from exc
                last_error = exc
            self.record("world.retry", tool=tool, attempt=attempt, error=str(last_error))
            err_lower = str(last_error).lower()
            wait = max(pause, min(1.5, policy.longest_pause_s)) if ("429" in err_lower or "rate limit" in err_lower or "too many requests" in err_lower) else pause
            if attempt >= policy.max_attempts or time.monotonic() + wait > deadline:
                raise TransientWorldError(f"{tool} failed after {attempt} attempt(s): {last_error}") from last_error
            await asyncio.sleep(wait)
            pause = min(wait * 2, policy.longest_pause_s)
        raise TransientWorldError(f"{tool} failed")


class ProductRuntime:
    def __init__(self, *, handler: DeliveryHandler, store: ProductStore, world: WorldTools, version: str,
                 hand_over: DeliveryHandler | None = None, product_id: str = "", reader: FactReader | None = None, retry: RetryPolicy = RetryPolicy(),
                 owner_id: str | None = None):
        self.handler = handler
        self.hand_over = hand_over
        self.store = store
        self.world = world
        self.version = version
        self.product_id = product_id
        self.reader = reader
        self.retry = retry
        self.owner_id = owner_id or f"{os.getpid()}-{uuid.uuid4().hex[:8]}"
        self._delivery_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
        self._action_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    def action_lock(self, key: str) -> asyncio.Lock:
        return self._action_locks[key]

    def health(self) -> tuple[bool, dict[str, Any]]:
        ok = self.store.ping()
        return ok, {"ok": ok, "version": self.version, "product_id": self.product_id}

    def begun_by(self, kind: str, payload: dict[str, Any]) -> str | None:
        """Goes by the item's own id. Two tickets about one order are two items, so the order says nothing."""
        own = [k for k in (f"{kind.split('.')[0]}_id", "id") if payload.get(k)]
        for key in own[:1] or [k for k, v in payload.items() if k.endswith("_id") and v]:
            if version := self.store.begun_by(key, payload[key]):
                return version
        return None

    async def _until_known(self, request_id: str, kind: str, payload: dict[str, Any]) -> None:
        """A person can decide on a request before the service has told the app its number. The decision then waits for the app,
        and goes to the version that made the request."""
        own = f"{kind.split('.')[0]}_id"
        if not payload.get(own) or not self.store.may_still_come(own, payload[own]):
            return
        self.store.record_step(request_id, self.version, "delivery.early", {"kind": kind, own: payload[own]})
        give_up_at = time.monotonic() + self.retry.wait_for_item_s
        while self.store.may_still_come(own, payload[own]) and time.monotonic() < give_up_at:
            await asyncio.sleep(self.retry.item_pause_s)
        if (version := self.store.begun_by(own, payload[own])) not in (None, self.version):
            raise TransientWorldError(f"{payload[own]} belongs to version {version}")

    @staticmethod
    def _item(kind: str, payload: dict[str, Any]) -> str:
        """The item's own id. A job or an event without one is its own item."""
        return next((str(payload[k]) for k in (f"{kind.split('.')[0]}_id", "id") if payload.get(k)), f"{kind} {canonical_json(payload)}")

    async def deliver(self, request_id: str, kind: str, virtual_now: str, payload: dict[str, Any], *, to_a_person: bool = False) -> Reply:
        """What happens only once, such as a ticket being opened, has one result, whatever request_id it comes with.
        An item that was once given to a person stays with them: whatever comes about it later goes to `hand_over` too."""
        self.store.record_delivery(request_id, kind, virtual_now, payload, self.version)
        happens_once = bool(payload) and kind.endswith(HAPPENS_ONCE)
        async with self._delivery_locks[f"{kind} {canonical_json(payload)}" if happens_once else request_id]:
            if not (done := self.store.finished_delivery(request_id)) and happens_once and (done := self.store.finished_like(kind, payload)):
                self.store.finish_delivery(request_id, done["status"], done["summary"], self.version)
            if done:
                self.store.record_step(request_id, self.version, "delivery.reused", done)
                return Reply(done["status"], done["summary"])
            item = self._item(kind, payload)
            if to_a_person:
                self.store.claim_once(WITH_A_PERSON, item)
            elif happens_once and not kind.endswith(".created"):
                await self._until_known(request_id, kind, payload)
            self.store.record_step(request_id, self.version, "delivery.started", {"kind": kind, "virtual_now": virtual_now})
            ctx = DeliveryContext(runtime=self, request_id=request_id, kind=kind, virtual_now=virtual_now, payload=payload)
            try:
                if self.store.load_state(WITH_A_PERSON, item):
                    if self.hand_over is None:
                        raise RuntimeError("app.py has no hand_over")
                    ctx.record("delivery.to_a_person", item=item)
                    reply = await self.hand_over(ctx)
                else:
                    reply = await self.handler(ctx)
            except BaseException as exc:
                self.store.record_step(request_id, self.version, "delivery.failed", {"error": f"{type(exc).__name__}: {exc}"})
                raise
            if not isinstance(reply, Reply) or reply.status not in VALID_STATUSES:
                raise ValueError(f"handler must return a Reply with status in {sorted(VALID_STATUSES)}")
            saved = self.store.finish_delivery(request_id, reply.status, reply.summary, self.version)
            self.store.record_step(request_id, self.version, "delivery.finished", saved)
            return Reply(saved["status"], saved["summary"])
