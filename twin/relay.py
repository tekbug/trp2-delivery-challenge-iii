import asyncio
import itertools
import time
from typing import Any

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import Response

from .caller import ToolFailed

OFFER_AGAIN_S = 30.0


class RelayServer:
    """Sim Hours' side of the relay, from its help page. How an item's fields are named inside is our guess."""

    def __init__(self, key: str, *, offer_again_s: float = OFFER_AGAIN_S, deadline_s: float | None = None, takes_s: float = 0.0):
        """`deadline_s`: a reply that comes later is refused as expired (a health call had 5 s on 18 December). `takes_s`: how long each
        relay call takes to arrive, as when Sim Hours is busy (2.9 s from sending to handing out, the same day)."""
        self.key = key
        self.offer_again_s = offer_again_s
        self.deadline_s, self.takes_s = deadline_s, takes_s
        self.expired: list[str] = []
        self._sent_at: dict[str, float] = {}
        self.refuse_next = 0
        self.offered: list[str] = []
        self.replies: dict[str, dict[str, Any]] = {}
        self._waiting: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._offers: dict[str, tuple[dict[str, Any], float]] = {}
        self._answered: dict[str, asyncio.Future[dict[str, Any]]] = {}
        self._numbers = itertools.count(1)
        mcp = MCPServer("relay")
        for tool in (self.endpoint_inbox_next, self.endpoint_inbox_ack, self.endpoint_reply):
            mcp.tool()(tool)
        inner = mcp.streamable_http_app(json_response=True, stateless_http=True, transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=False))

        async def app(scope, receive, send):
            if scope["type"] == "http":
                token = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1")
                if token != f"Bearer {self.key}":
                    return await Response(status_code=401)(scope, receive, send)
                if self.refuse_next > 0:
                    self.refuse_next -= 1
                    return await Response(status_code=502)(scope, receive, send)
            await inner(scope, receive, send)

        self.app = app

    async def endpoint_inbox_next(self, wait_s: int = 20) -> dict[str, Any]:
        """The next item for this endpoint."""
        await asyncio.sleep(self.takes_s)
        for message_id, (item, offered_at) in list(self._offers.items()):
            if time.monotonic() - offered_at > self.offer_again_s:
                return self._offer(item)
        try:
            return self._offer(await asyncio.wait_for(self._waiting.get(), wait_s))
        except TimeoutError:
            return {"item": None}

    async def endpoint_inbox_ack(self, message_id: str) -> dict[str, Any]:
        """Say an item arrived."""
        await asyncio.sleep(self.takes_s)
        return {"acked": self._offers.pop(message_id, None) is not None}

    async def endpoint_reply(self, message_id: str, output: dict[str, Any] | None = None,
                             error: dict[str, Any] | None = None) -> dict[str, Any]:
        """Answer an item."""
        await asyncio.sleep(self.takes_s)
        self._offers.pop(message_id, None)  # The first answer wins: an answered item is not handed out again
        if message_id not in self._answered:
            return {"status": "unknown"}
        if message_id in self.replies:
            return {"status": "duplicate"}
        if self.deadline_s is not None and time.monotonic() - self._sent_at[message_id] > self.deadline_s:
            self.expired.append(message_id)
            self.replies[message_id] = {"output": None, "error": {"code": "expired"}}
            self._answered[message_id].set_result(self.replies[message_id])
            return {"status": "expired"}
        self.replies[message_id] = {"output": output, "error": error}
        self._answered[message_id].set_result(self.replies[message_id])
        return {"status": "accepted"}

    async def send(self, kind: str, *, message_id: str = "", **fields: Any) -> dict[str, Any]:
        message_id = message_id or f"msg-{next(self._numbers)}"
        answered = self._answered[message_id] = asyncio.get_running_loop().create_future()
        self._sent_at[message_id] = time.monotonic()
        self._waiting.put_nowait({"message_id": message_id, "kind": kind, "sent_wall_ms": int(time.time() * 1000)} | fields)
        return await answered

    async def call(self, tool: str, **args: Any) -> dict[str, Any]:
        reply = await self.send("call", tool=tool, input=args)
        if reply["error"]:
            raise ToolFailed(str(reply["error"]))
        return reply["output"]

    async def webhook(self, run_id: str, event_id: str, kind: str, at: str, data: dict[str, Any]) -> bool:
        reply = await self.send("webhook", run_id=run_id, webhook_id=event_id, input={"type": kind, "timestamp": at, "data": data})
        return bool(reply["output"] and reply["output"].get("received"))

    def _offer(self, item: dict[str, Any]) -> dict[str, Any]:
        self.offered.append(item["message_id"])
        self._offers[item["message_id"]] = (item, time.monotonic())
        return {"item": item}
