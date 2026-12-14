"""Call a front door as Sim Hours would: MCP over HTTP, with the bearer secret and a signature on every request."""

import time
from contextlib import asynccontextmanager
from typing import Any

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from harness.signature import sign


class SimHoursAuth(httpx2.Auth):
    requires_request_body = True

    def __init__(self, secret: str):
        self.secret = secret

    def auth_flow(self, request):
        request.headers["Authorization"] = f"Bearer {self.secret}"
        request.headers["X-SimHours-Signature"] = sign(self.secret, request.content, int(time.time()))
        yield request


class ToolFailed(Exception):
    pass


class Caller:
    def __init__(self, client: Client):
        self._client = client
        self.protocol = client.protocol_version

    async def call(self, tool: str, **args: Any) -> dict[str, Any]:
        result = await self._client.call_tool(tool, args)
        if result.is_error:
            raise ToolFailed(result.content[0].text if result.content else tool)
        return result.structured_content


@asynccontextmanager
async def calling(url: str, secret: str, mode: str = "auto"):
    """`mode="legacy"` opens the older handshake. We do not know yet which one Sim Hours uses."""
    async with httpx2.AsyncClient(auth=SimHoursAuth(secret), timeout=150) as http:
        async with Client(streamable_http_client(url, http_client=http), mode=mode) as client:
            yield Caller(client)
