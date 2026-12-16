import base64
import binascii
import hashlib
import hmac
import json
import time
from collections.abc import Awaitable, Callable, Mapping
from typing import Any

MAX_AGE_S = 300
MAX_BODY_BYTES = 4 * 1024 * 1024


def sign(secret: str, body: bytes, t: int) -> str:
    mac = hmac.new(secret.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={t},v1={mac}"


def standard_headers(secret: str, message_id: str, body: bytes, t: int) -> dict[str, str]:
    mac = hmac.new(_signing_key(secret), f"{message_id}.{t}.".encode() + body, hashlib.sha256).digest()
    return {"webhook-id": message_id, "webhook-timestamp": str(t), "webhook-signature": f"v1,{base64.b64encode(mac).decode()}"}


def is_valid(secret: str, headers: Mapping[str, str], body: bytes, now: float) -> bool:
    """The contract page signs with Standard Webhooks, and the brief with its own header. Both prove the same secret."""
    if "webhook-signature" in headers:
        return _is_standard(secret, headers, body, now)
    return _is_from_the_brief(secret, headers, body, now)


def _is_standard(secret: str, headers: Mapping[str, str], body: bytes, now: float) -> bool:
    message_id, stamp = headers.get("webhook-id", ""), headers.get("webhook-timestamp", "")
    if not message_id or not _is_fresh(stamp, now):
        return False
    expected = standard_headers(secret, message_id, body, int(stamp))["webhook-signature"].encode()
    return any(hmac.compare_digest(expected, sent.encode()) for sent in headers["webhook-signature"].split())


def _is_from_the_brief(secret: str, headers: Mapping[str, str], body: bytes, now: float) -> bool:
    if not hmac.compare_digest(headers.get("authorization", "").encode(), f"Bearer {secret}".encode()):
        return False
    parts = dict(p.strip().split("=", 1) for p in headers.get("x-simhours-signature", "").split(",") if "=" in p)
    stamp = parts.get("t", "")
    if not _is_fresh(stamp, now):
        return False
    expected = sign(secret, body, int(stamp)).split("v1=", 1)[1]
    return hmac.compare_digest(expected.encode(), parts.get("v1", "").encode())


def _is_fresh(stamp: str, now: float) -> bool:
    return stamp.isascii() and stamp.isdigit() and abs(now - int(stamp)) <= MAX_AGE_S


def _signing_key(secret: str) -> bytes:
    if secret.startswith("whsec_"):
        try:
            return base64.b64decode(secret.removeprefix("whsec_"), validate=True)
        except binascii.Error:
            pass
    return secret.encode()


class SignatureGate:
    """`on_event` takes what is signed and is no MCP call: an event from the client's services. It answers None when nobody we know signed it."""

    def __init__(self, app, secret: str | None, on_event: Callable[[dict[str, str], bytes, dict[str, Any]], Awaitable[dict[str, Any] | None]]):
        if secret == "":
            raise ValueError("the registration secret is empty: every call would be refused or, worse, accepted")
        self.app = app
        self.secret = secret
        self.on_event = on_event

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] == "/health":
            return await self.app(scope, receive, send)
        body, more = b"", True
        while more:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body += message.get("body", b"")
            more = message.get("more_body", False)
            if len(body) > MAX_BODY_BYTES:
                return await self._refuse(send, 413)
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        if event := _event_in(headers, body):
            answer = await self.on_event(headers, body, event)
            return await (self._refuse(send, 401) if answer is None else self._say(send, 200, json.dumps(answer).encode()))
        if self.secret is not None and not is_valid(self.secret, headers, body, time.time()):
            return await self._refuse(send, 401)

        replayed = False

        async def replay():
            nonlocal replayed
            if replayed:
                return await receive()
            replayed = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, replay, send)

    @staticmethod
    async def _say(send, status: int, body: bytes = b"") -> None:
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-length", str(len(body)).encode()), (b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": body})

    async def _refuse(self, send, status: int) -> None:
        await self._say(send, status)


def _event_in(headers: Mapping[str, str], body: bytes) -> dict[str, Any] | None:
    """Sim Hours does not say at which address an event arrives, so it is known by what it is: signed, with a type, and no MCP call."""
    if "webhook-signature" not in headers:
        return None
    try:
        event = json.loads(body)
    except ValueError:
        return None
    return event if isinstance(event, dict) and isinstance(event.get("type"), str) and "jsonrpc" not in event else None
