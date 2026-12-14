"""The smallest world an order can point at. It has the tools the brief names for every scenario, and one service.

The real tools' parameters are known only where the brief gives them. First contact records the rest.
"""

from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import Response


class SmallWorld:
    def __init__(self, factory_token: str, app_token: str, refuse_build: str | None = None):
        self.tokens = {factory_token: "factory", app_token: "app"}
        self.calls: list[tuple[str, dict[str, Any]]] = []
        mcp = MCPServer("world")

        @mcp.tool()
        async def view() -> dict[str, Any]:
            """The run as it stands."""
            return {"virtual_now": "2026-12-14T09:00:00-07:00", "people": [{"persona_id": "rosa", "role": "Head of operations"}]}

        @mcp.tool()
        async def mark_build_complete(order_id: str, release: dict[str, Any]) -> dict[str, Any]:
            """Starts the shift."""
            if refuse_build:
                raise ToolError(refuse_build)
            self.calls.append(("mark_build_complete", {"order_id": order_id, "release": release}))
            return {"ok": True}

        @mcp.tool()
        async def report_change_live(order_id: str, version: str, commit_sha: str) -> dict[str, Any]:
            """The change is live."""
            self.calls.append(("report_change_live", {"order_id": order_id, "version": version, "commit_sha": commit_sha}))
            return {"ok": True}

        @mcp.tool()
        async def helpdesk_get_ticket(ticket_id: str) -> dict[str, Any]:
            """One ticket."""
            return {"ticket_id": ticket_id}

        inner = mcp.streamable_http_app(json_response=True, stateless_http=True, transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=False))

        async def app(scope, receive, send):
            if scope["type"] == "http":
                token = dict(scope["headers"]).get(b"authorization", b"").decode().removeprefix("Bearer ")
                if token not in self.tokens:
                    return await Response(status_code=401)(scope, receive, send)
            await inner(scope, receive, send)

        self.app = app
