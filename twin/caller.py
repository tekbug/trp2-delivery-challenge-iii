import json
import time
from contextlib import asynccontextmanager
from typing import Any

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from harness.signature import sign, standard_headers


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
    async with httpx2.AsyncClient(auth=SimHoursAuth(secret), timeout=150) as http:
        async with Client(streamable_http_client(url, http_client=http), mode=mode) as client:
            yield Caller(client)


class OverHttps:
    """Sim Hours calling the front door itself, with no relay between. Takes the relay's place in a run."""

    def __init__(self, url: str, secret: str):
        self.url = url
        self.secret = secret
        self.webhook_secret = ""

    async def call(self, tool: str, **args: Any) -> dict[str, Any]:
        if tool == "submit_order":
            self.webhook_secret = args["world"]["webhook_secret"]
        async with calling(self.url, self.secret) as door:
            return await door.call(tool, **args)

    async def webhook(self, run_id: str, event_id: str, kind: str, at: str, data: dict[str, Any]) -> bool:
        body = json.dumps({"type": kind, "timestamp": at, "data": data}).encode()
        async with httpx2.AsyncClient(timeout=30) as http:
            answer = await http.post(self.url, content=body, headers=standard_headers(self.webhook_secret, event_id, body, int(time.time())))
        return answer.status_code == 200 and bool(answer.json().get("received"))
