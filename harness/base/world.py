import asyncio
from contextlib import asynccontextmanager
from typing import Any

import httpx2
from mcp import Client, MCPError
from mcp.client.streamable_http import streamable_http_client

from .runtime import PermanentWorldError, TransientWorldError, is_transient_error

TRANSIENT_HTTP = frozenset({408, 429, 502, 503, 504})


def opened(answer: Any) -> tuple[Any, str]:
    """Sim Hours puts a service's answer inside two envelopes, and a refusal comes back as a successful call. Gives the answer, or the refusal."""
    if isinstance(answer, dict) and {"ok", "data", "error"} <= answer.keys():
        if answer["ok"] is not True:
            return None, _words(answer["error"])
        answer = answer["data"]
    if isinstance(answer, dict) and {"status", "response", "tool"} <= answer.keys():
        if answer["status"] != "ok":
            return None, _words(answer["response"])
        answer = answer["response"]
    return answer, ""


def _words(refusal: Any) -> str:
    if isinstance(refusal, dict):
        return ", ".join(str(v) if k in ("error", "code", "message") else f"{k}: {v}" for k, v in refusal.items()) or "refused"
    return str(refusal or "refused")


def _classify(message: str, status: int | None) -> Exception:
    if status in TRANSIENT_HTTP or (status is None and is_transient_error(message)):
        return TransientWorldError(message)
    return PermanentWorldError(message)


class McpWorld:
    def __init__(self, mcp_url: str, app_token: str, *, timeout_s: float = 60.0):
        self.mcp_url = mcp_url
        self._app_token = app_token
        self.timeout_s = timeout_s
        self._line: asyncio.Task | None = None
        self._ready: asyncio.Future | None = None

    @asynccontextmanager
    async def _open(self):
        refusals: list[int] = []

        async def note_refusal(response: httpx2.Response) -> None:
            if response.status_code >= 400:
                refusals.append(response.status_code)

        entered, raised_inside = False, None
        try:
            async with httpx2.AsyncClient(
                headers={"Authorization": f"Bearer {self._app_token}"},
                timeout=self.timeout_s,
                event_hooks={"response": [note_refusal]},
            ) as http:
                async with Client(streamable_http_client(self.mcp_url, http_client=http)) as client:
                    entered = True
                    try:
                        yield client, refusals
                    except BaseException as exc:
                        raised_inside = exc
        except httpx2.HTTPError as exc:
            raise TransientWorldError(f"world transport error: {type(exc).__name__}") from exc
        except Exception as exc:
            if entered:
                raise
            status = refusals[-1] if refusals else None
            suffix = f" (HTTP {status})" if status else ""
            raise _classify(f"world refused connection{suffix}: {exc}", status) from exc
        if raised_inside is not None:
            raise raised_inside

    async def tools(self) -> list[dict[str, Any]]:
        async with self._open() as (client, _):
            listed = await client.list_tools()
            return [t.model_dump(mode="json", by_alias=True, exclude_none=True) for t in listed.tools]

    async def _connected(self) -> tuple[Client, list[int]]:
        """One connection for all calls: opening one took the real service 12 seconds under load, and a call on an open one 0.3."""
        if self._line is None or self._line.done():
            self._ready = asyncio.get_running_loop().create_future()
            self._line = asyncio.create_task(self._hold(self._ready))
        return await asyncio.shield(self._ready)

    async def _hold(self, ready: asyncio.Future) -> None:
        """The MCP client must be opened and closed by the same task."""
        try:
            async with self._open() as connected:
                ready.set_result(connected)
                await asyncio.Event().wait()
        except Exception as exc:
            if not ready.done():
                ready.set_exception(exc if isinstance(exc, (TransientWorldError, PermanentWorldError)) else TransientWorldError(f"world: {exc!r}"))

    def _hang_up(self, ready: asyncio.Future | None) -> None:
        if self._line is not None and self._ready is ready:
            self._line.cancel()
            self._line = None

    async def call(self, tool: str, **args: Any) -> Any:
        client, refusals = await self._connected()
        ready = self._ready
        refusals.clear()
        try:
            async with asyncio.timeout(self.timeout_s):
                result = await client.call_tool(tool, args)
        except MCPError as exc:
            status = refusals[-1] if refusals else None
            suffix = f" (HTTP {status})" if status else ""
            if status is not None or is_transient_error(str(exc)):
                self._hang_up(ready)
            raise _classify(f"{tool}: {exc}{suffix}", status) from exc
        except Exception as exc:
            self._hang_up(ready)
            raise TransientWorldError(f"{tool}: the connection was lost: {type(exc).__name__}") from exc
        text = "\n".join(c.text for c in result.content if c.type == "text")
        answer, refusal = opened(result.structured_content if result.structured_content is not None else text)
        if result.is_error or refusal:
            raise _classify(f"{tool}: {refusal or text}", None)
        return answer
