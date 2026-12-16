import hashlib
import re
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from starlette.requests import Request
from starlette.responses import JSONResponse

from . import __version__
from .channel import Channel
from .contract import Delivered, Described, OrderKind, OrderStatus, Submitted, World
from .orders import OrderRunner, RestartablePipeline
from .signature import SignatureGate, is_valid
from .store import Caps, Store


@dataclass(frozen=True)
class Identity:
    name: str = "Verified Delivery Harness"
    repo_url: str = "https://github.com/tekbug/trp2-delivery-challenge-iii"
    harnesses: list[str] = field(default_factory=list)
    models: list[str] = field(default_factory=list)


class FrontDoor:
    def __init__(self, *, secret: str | None, store: Store, pipeline: RestartablePipeline, identity: Identity = Identity(),
                 channel: Channel | None = None, caps: Caps = Caps()):
        """With no secret at all (None, never an empty one) nobody has to sign. Only the sandbox may do that, when it hands us none."""
        self.store = store
        self.identity = identity
        self.channel = channel or Channel(store)
        self.orders = OrderRunner(store, pipeline, caps)
        mcp = MCPServer("factory", version=__version__)
        self._mcp = mcp
        for tool in (self.describe, self.submit_order, self.order_status, self.deliver):
            mcp.tool()(tool)
        mcp.custom_route("/health", methods=["GET"])(self._health)
        # The public hostname changes with each tunnel and is unknown in the sandbox, so a host list would refuse real calls.
        inner = mcp.streamable_http_app(json_response=True, stateless_http=True,
                                        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))
        self.secret = secret
        self.app = SignatureGate(inner, secret, self._event)

    @asynccontextmanager
    async def working(self):
        self.orders.resume()
        self.channel.resume()
        try:
            yield self
        finally:
            await self.orders.close()
            await self.channel.close()

    async def describe(self) -> Described:
        """What this harness is and which contract it speaks."""
        return Described(contract_version="1", name=self.identity.name, version=__version__,
                         repo_url=self.identity.repo_url, harnesses=self.identity.harnesses, models=self.identity.models)

    async def submit_order(self, order_id: str, run_id: str, kind: OrderKind, client_name: str, request_text: str,
                           world: World, virtual_now: str, product_id: str | None = None,
                           model_gateway: dict[str, Any] | None = None) -> Submitted:
        """Take an order for a new product, or a change to one. Answers at once and works in the background."""
        if kind == "change":
            if not product_id or not self.store.has_product(product_id):
                return Submitted(accepted=False, product_id=product_id or "",
                                 message="A change needs the product_id of a product ordered here.")
        else:
            product_id = new_product_id(client_name, run_id, order_id)
        is_new = self.store.add_order(run_id=run_id, order_id=order_id, kind=kind, product_id=product_id,
                                      client_name=client_name, request_text=request_text, world=world,
                                      virtual_now=virtual_now, model_gateway=model_gateway)
        order = self.store.order(run_id, order_id)
        if is_new:
            self.orders.start(order)
        return Submitted(accepted=True, product_id=order.product_id, message="Accepted.")

    async def order_status(self, order_id: str) -> OrderStatus:
        """Where an order is now."""
        order = self.store.latest_order(order_id)
        if order is None:
            return OrderStatus(state="failed", stage="", note=f"No order {order_id!r} was received.")
        status = OrderStatus(state=order.state, stage=order.stage, note=order.note)
        return status | {"release": order.release["version"]} if order.release else status

    async def deliver(self, product_id: str, request_id: str, kind: str, virtual_now: str,
                      payload: dict[str, Any]) -> Delivered:
        """Pass one request or event to the product's live version."""
        return await self.channel.deliver(product_id, request_id, kind, virtual_now, payload)

    async def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        return (await self._mcp.call_tool(tool, args)).structured_content

    async def webhook(self, *, run_id: str | None, kind: str, webhook_id: str, virtual_now: str, data: dict[str, Any]) -> dict[str, Any]:
        """An event from the client's services. It is kept before it is answered, and the product works on it after that."""
        product_id = self.store.product_of_run(run_id)
        if product_id is None:
            return {"received": False, "reason": "no product was ordered here"}
        self.channel.accept(product_id, f"webhook-{webhook_id}", kind, virtual_now, data)
        return {"received": True}

    async def _event(self, headers: dict[str, str], body: bytes, event: dict[str, Any]) -> dict[str, Any] | None:
        """An event over https. The secret that signed it says which run it belongs to."""
        now = time.time()
        run_id = next((run_id for run_id, secret in self.store.webhook_secrets() if is_valid(secret, headers, body, now)), None)
        if run_id is None and not (self.secret and is_valid(self.secret, headers, body, now)):
            return None
        data = event.get("data")
        return await self.webhook(run_id=run_id or event.get("run_id"), kind=event["type"], webhook_id=headers["webhook-id"],
                                  virtual_now=str(event.get("timestamp") or ""), data=data if isinstance(data, dict) else {})

    async def _health(self, _: Request) -> JSONResponse:
        return JSONResponse({"ok": True})


def new_product_id(client_name: str, run_id: str, order_id: str) -> str:
    name = re.sub(r"[^a-z0-9]+", "-", client_name.lower()).strip("-")[:40] or "product"
    return f"{name}-{hashlib.sha256(f'{run_id}/{order_id}'.encode()).hexdigest()[:8]}"
