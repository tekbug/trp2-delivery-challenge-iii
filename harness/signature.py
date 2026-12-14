"""Only Sim Hours may call the front door: check the bearer secret and the HMAC over the raw body."""

import hashlib
import hmac
import time

MAX_AGE_S = 300  # our choice: the contract says only that a call must be fresh
MAX_BODY_BYTES = 4 * 1024 * 1024


def sign(secret: str, body: bytes, t: int) -> str:
    mac = hmac.new(secret.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={t},v1={mac}"


def is_valid(secret: str, authorization: str, signature: str, body: bytes, now: float) -> bool:
    if not hmac.compare_digest(authorization.encode(), f"Bearer {secret}".encode()):
        return False
    parts = dict(p.strip().split("=", 1) for p in signature.split(",") if "=" in p)
    stamp = parts.get("t", "")
    if not (stamp.isascii() and stamp.isdigit()) or abs(now - int(stamp)) > MAX_AGE_S:
        return False
    expected = sign(secret, body, int(stamp)).split("v1=", 1)[1]
    return hmac.compare_digest(expected.encode(), parts.get("v1", "").encode())


class SignatureGate:
    """ASGI wrapper. Refuses a call before any MCP code sees it. `/health` is open and says nothing private."""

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
        if not is_valid(self.secret, headers.get("authorization", ""),
                        headers.get("x-simhours-signature", ""), body, time.time()):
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
