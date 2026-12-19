from contextlib import asynccontextmanager
from typing import Any

import httpx2
from mcp import Client, MCPError
from mcp.client.streamable_http import streamable_http_client

from .runtime import PermanentWorldError, TokenExpiredError, TransientWorldError, is_transient_error

TRANSIENT_HTTP = frozenset({408, 429, 500, 502, 503, 504})
AUTH_EXPIRED_HTTP = frozenset({401, 403})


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
    if status in AUTH_EXPIRED_HTTP:
        return TokenExpiredError(message)
    if status in TRANSIENT_HTTP or (status is None and is_transient_error(message)):
        return TransientWorldError(message)
    return PermanentWorldError(message)


def _leaves(exc: BaseException) -> list[BaseException]:
    if isinstance(exc, BaseExceptionGroup):
        return [leaf for sub in exc.exceptions for leaf in _leaves(sub)]
    return [exc]


def _transport_cause(exc: BaseException) -> BaseException | None:
    """Return the first transient network/timeout error nested inside `exc` (including anyio ExceptionGroups)."""
    for leaf in _leaves(exc):
        if isinstance(leaf, (httpx2.HTTPError, TimeoutError, ConnectionError)):
            return leaf
        if isinstance(leaf, Exception) and is_transient_error(f"{type(leaf).__name__}: {leaf}"):
            return leaf
    return None


class McpWorld:
    def __init__(self, mcp_url: str, app_token: str, *, timeout_s: float = 15.0):
        self.mcp_url = mcp_url
        self._app_token = app_token
        self.timeout_s = timeout_s
        self.token_expired = False

    def _note_status(self, status: int | None) -> None:
        if status in AUTH_EXPIRED_HTTP:
            self.token_expired = True

    @asynccontextmanager
    async def _open(self):
        if self.token_expired:
            raise TokenExpiredError("world token expired (circuit open; no further calls made)")
        refusals: list[int] = []

        async def note_refusal(response: httpx2.Response) -> None:
            if response.status_code >= 400:
                refusals.append(response.status_code)
                self._note_status(response.status_code)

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
        except BaseException as exc:
            if isinstance(exc, (KeyboardInterrupt, SystemExit, TokenExpiredError)):
                raise
            status = refusals[-1] if refusals else None
            if status in AUTH_EXPIRED_HTTP:
                raise TokenExpiredError(f"world rejected token (HTTP {status})") from exc
            if cause := _transport_cause(exc):
                raise TransientWorldError(f"world transport error: {type(cause).__name__}: {cause}") from exc
            if entered:
                raise
            suffix = f" (HTTP {status})" if status else ""
            raise _classify(f"world refused connection{suffix}: {exc}", status) from exc
        if raised_inside is not None:
            if isinstance(raised_inside, TokenExpiredError):
                raise raised_inside
            if cause := _transport_cause(raised_inside):
                raise TransientWorldError(f"world transport error: {type(cause).__name__}: {cause}") from raised_inside
            raise raised_inside

    async def tools(self) -> list[dict[str, Any]]:
        async with self._open() as (client, _):
            listed = await client.list_tools()
            return [t.model_dump(mode="json", by_alias=True, exclude_none=True) for t in listed.tools]

    async def call(self, tool: str, **args: Any) -> Any:
        async with self._open() as (client, refusals):
            refusals.clear()
            try:
                result = await client.call_tool(tool, args)
            except MCPError as exc:
                status = refusals[-1] if refusals else None
                self._note_status(status)
                suffix = f" (HTTP {status})" if status else ""
                raise _classify(f"{tool}: {exc}{suffix}", status) from exc
            text = "\n".join(c.text for c in result.content if c.type == "text")
            answer, refusal = opened(result.structured_content if result.structured_content is not None else text)
            if result.is_error or refusal:
                raise _classify(f"{tool}: {refusal or text}", None)
            return answer
