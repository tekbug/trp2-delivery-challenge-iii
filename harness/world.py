from contextlib import asynccontextmanager
from typing import Any

import httpx2
from mcp import Client, MCPError
from mcp.client.streamable_http import streamable_http_client

from .base.world import opened


class WorldError(Exception):
    pass


class WorldClient:
    def __init__(self, client: Client, refusals: list[int]):
        self._client = client
        self._refusals = refusals
        self.protocol = client.protocol_version

    async def tools(self) -> list[dict[str, Any]]:
        listed = await self._client.list_tools()
        return [t.model_dump(mode="json", by_alias=True, exclude_none=True) for t in listed.tools]

    async def call(self, tool: str, **args: Any) -> Any:
        self._refusals.clear()
        try:
            result = await self._client.call_tool(tool, args)
        except MCPError as e:
            raise WorldError(f"{tool}: {e}{http_status(self._refusals)}") from e
        text = "\n".join(c.text for c in result.content if c.type == "text")
        answer, refusal = opened(result.structured_content if result.structured_content is not None else text)
        if result.is_error or refusal:
            raise WorldError(f"{tool}: {refusal or text}")
        return answer


def http_status(refusals: list[int]) -> str:
    """The MCP client's own errors leave the HTTP status out, and it is the part that says what went wrong."""
    return f" (HTTP {refusals[-1]})" if refusals else ""


@asynccontextmanager
async def entering(mcp_url: str, token: str):
    refusals: list[int] = []

    async def note_refusal(response: httpx2.Response) -> None:
        if response.status_code >= 400:
            refusals.append(response.status_code)

    entered, raised_inside = False, None
    try:
        async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}, timeout=60,
                                      event_hooks={"response": [note_refusal]}) as http:
            async with Client(streamable_http_client(mcp_url, http_client=http)) as client:
                entered = True
                try:
                    yield WorldClient(client, refusals)
                except Exception as e:
                    raised_inside = e
    except Exception as e:
        if entered or not refusals:
            raise
        raise WorldError(f"The world refused to open{http_status(refusals)}") from e
    if raised_inside:
        raise raised_inside
