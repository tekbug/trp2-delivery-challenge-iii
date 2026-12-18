import asyncio
from datetime import UTC, datetime
import json
import logging
import time
from pathlib import Path
from typing import Any

from .door import FrontDoor
from .world import WorldClient, entering

log = logging.getLogger("harness.relay")

TOOL_NAMES = ("tool", "tool_name", "name")
INPUT_NAMES = ("input", "arguments", "args", "payload", "body")


class NotUnderstood(Exception):
    pass


ACK_AFTER_S = 10.0  # Well before the relay hands an unacknowledged item out again, after 30 s


class Relay:
    def __init__(self, door: FrontDoor, url: str, key: str, *, keep: Path | None = None, pollers: int = 2, wait_s: int = 20,
                 pause_s: float = 1.0, longest_pause_s: float = 30.0, tell_for_s: float = 120.0):
        self.door = door
        self.url = url
        self.key = key
        self.keep = keep
        self.pollers = pollers
        self.wait_s = wait_s
        self.ack_after_s = ACK_AFTER_S
        self.pause_s = pause_s
        self.longest_pause_s = longest_pause_s
        self.tell_for_s = tell_for_s
        self._client: WorldClient | None = None
        self._answers: dict[str, asyncio.Task[dict[str, Any]]] = {}
        self._handling: set[asyncio.Task[None]] = set()
        self._shapes: set[str] = set()

    async def run(self) -> None:
        pause = self.pause_s
        while True:
            connected_at = time.monotonic()
            connection = asyncio.create_task(self._connection())
            try:
                await asyncio.wait([connection])
            finally:
                connection.cancel()
                [ended] = await asyncio.gather(connection, return_exceptions=True)
                self._client = None
            if time.monotonic() - connected_at > self.longest_pause_s:
                pause = self.pause_s
            log.error("the relay connection ended, trying again in %g s: %s", pause, _causes(ended))
            await asyncio.sleep(pause)
            pause = min(pause * 2, self.longest_pause_s)

    async def _connection(self) -> None:
        """A task of its own: the MCP client cancels the task it runs in when its connection breaks, and that must not end `run`."""
        async with entering(self.url, self.key) as self._client:
            log.info("connected to the relay, waiting for calls")
            polling = [asyncio.create_task(self._poll(self._client)) for _ in range(self.pollers)]
            try:
                await asyncio.wait(polling, return_when=asyncio.FIRST_EXCEPTION)
            finally:
                for poll in polling:
                    poll.cancel()
                ended = await asyncio.gather(*polling, return_exceptions=True)
            raise next(e for e in ended if not isinstance(e, asyncio.CancelledError))

    async def _poll(self, client: WorldClient) -> None:
        while True:
            asked_at = time.monotonic()
            item = (await client.call("endpoint_inbox_next", wait_s=self.wait_s) or {}).get("item")
            if item:
                handling = asyncio.create_task(self._handle(item))
                self._handling.add(handling)
                handling.add_done_callback(self._handling.discard)
            elif time.monotonic() - asked_at < self.pause_s:
                await asyncio.sleep(self.pause_s)

    async def _handle(self, item: dict[str, Any]) -> None:
        message_id, taken_at = item["message_id"], datetime.now(UTC).isoformat(timespec="milliseconds")
        self._note_shape(item)
        if message_id not in self._answers:
            self._answers[message_id] = asyncio.create_task(self._answer(item))
        answer = self._answers[message_id]
        # The reply alone answers. An acknowledgement only keeps an item from being handed out again after 30 s, and before a quick
        # reply it costs a round trip: on 18 December that put a 5 s health call past its deadline.
        await asyncio.wait([answer], timeout=self.ack_after_s)
        if not answer.done():
            await self._tell("endpoint_inbox_ack", message_id=message_id)
        told = await self._tell("endpoint_reply", message_id=message_id, **await answer)
        if not told or told.get("status") not in ("accepted", "duplicate"):
            log.error("the reply to %s %s was not taken: %s (sent %s, deadline %s, taken by us %s, answered %s)", item.get("kind"), message_id, told,
                      item.get("sent_at"), item.get("deadline"), taken_at, datetime.now(UTC).isoformat(timespec="milliseconds"))

    async def _answer(self, item: dict[str, Any]) -> dict[str, Any]:
        try:
            return {"output": await self._do(item)}
        except NotUnderstood as e:
            log.error("%s", e)
            return {"error": {"code": "not_understood"}}
        except Exception:
            log.exception("a %s call failed", item.get("kind"))
            return {"error": {"code": "internal"}}

    async def _do(self, item: dict[str, Any]) -> dict[str, Any]:
        kind, given = item.get("kind"), _first(item, INPUT_NAMES) or {}
        if isinstance(given, str):
            given = json.loads(given)
        if kind == "health":
            return await self.door.call("describe", {})
        if kind == "call":
            if not (tool := _first(item, TOOL_NAMES)):
                raise NotUnderstood(f"a call names no tool: {shape_of(item)}")
            return await self.door.call(tool, given)
        if kind == "webhook":
            event = given if "type" in given else item
            if not isinstance(event.get("type"), str):
                raise NotUnderstood(f"a webhook has no type: {shape_of(item)}")
            return await self.door.webhook(run_id=item.get("run_id") or event.get("run_id"), kind=event["type"],
                                           webhook_id=item.get("webhook_id") or event.get("id") or item["message_id"],
                                           virtual_now=str(event.get("timestamp") or ""), data=event.get("data") or {})
        if kind == "probe":
            return {"ok": True}
        raise NotUnderstood(f"unknown kind of item {kind!r}: {shape_of(item)}")

    async def _tell(self, tool: str, **args: Any) -> dict[str, Any] | None:
        """Outlives the connection: an acknowledged item is not offered again, so a reply lost with it would be a missed delivery."""
        give_up_at = time.monotonic() + self.tell_for_s
        while time.monotonic() < give_up_at:
            if self._client:
                try:
                    return await self._client.call(tool, **args)
                except Exception as e:
                    log.warning("%s failed: %s", tool, _causes(e))
            await asyncio.sleep(self.pause_s / 4)
        return None

    def _note_shape(self, item: dict[str, Any]) -> None:
        shape = json.dumps(shape_of(item))
        if self.keep and shape not in self._shapes:
            self._shapes.add(shape)
            self.keep.parent.mkdir(parents=True, exist_ok=True)
            with self.keep.open("a") as f:
                f.write(shape + "\n")


def shape_of(value: Any) -> Any:
    """Field names and types only. An item carries the world's tokens, so its values must not be kept."""
    if isinstance(value, dict):
        return {k: value[k] if k == "kind" else shape_of(value[k]) for k in value}
    if isinstance(value, list):
        return [shape_of(value[0])] if value else []
    return type(value).__name__


def _first(item: dict[str, Any], names: tuple[str, ...]) -> Any:
    return next((item[n] for n in names if item.get(n)), None)


def _causes(e: BaseException) -> str:
    return "; ".join(map(_causes, e.exceptions)) if isinstance(e, BaseExceptionGroup) else f"{type(e).__name__}: {e}"
