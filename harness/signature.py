import base64
import binascii
import hashlib
import hmac
import time
from collections.abc import Mapping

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
    def __init__(self, app, secret: str):
        if not secret:
            raise ValueError("the registration secret is empty: every call would be refused or, worse, accepted")
        self.app = app
        self.secret = secret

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
        if not is_valid(self.secret, headers, body, time.time()):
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
    async def _refuse(send, status: int) -> None:
        await send({"type": "http.response.start", "status": status, "headers": [(b"content-length", b"0")]})
        await send({"type": "http.response.body", "body": b""})
