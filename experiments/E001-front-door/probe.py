"""E001: can one small MCP server satisfy Factory contract v1's transport rules?

Run: .venv/bin/python experiments/E001-front-door/probe.py
Starts a throwaway server on a local port, calls it, and writes result.json beside this file.
"""
import asyncio, hashlib, hmac, json, secrets, sqlite3, tempfile, time
from pathlib import Path
from typing import TypedDict

import httpx2
import uvicorn
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

SECRET = secrets.token_hex(16)
PORT = 8791
URL = f"http://127.0.0.1:{PORT}/mcp"
PUBLIC_HOST = "factory.example.com"
MAX_AGE_S = 300

side_effects: list[str] = []
content_types: set[str] = set()
db = sqlite3.connect(Path(tempfile.mkdtemp()) / "e001.db", isolation_level=None)
db.execute("create table deliveries (request_id text primary key, result text)")

mcp = MCPServer("e001")


class Described(TypedDict):
    contract_version: str
    name: str


class Delivered(TypedDict):
    request_id: str
    n: int


@mcp.tool()
async def describe() -> Described:
    return {"contract_version": "1", "name": "e001"}


@mcp.tool()
async def describe_untyped() -> dict:
    """Same answer, typed as a bare dict: shows what the caller then receives."""
    return {"contract_version": "1", "name": "e001"}


@mcp.tool()
async def deliver_naive(request_id: str) -> Delivered:
    """Control: looks for a stored answer, then acts. Two calls at once both find nothing."""
    row = db.execute("select result from deliveries where request_id=?", (request_id,)).fetchone()
    if row:
        return json.loads(row[0])
    await asyncio.sleep(0.5)
    side_effects.append(request_id)
    answer = {"request_id": request_id, "n": len(side_effects)}
    db.execute("insert or replace into deliveries values (?, ?)", (request_id, json.dumps(answer)))
    return answer


@mcp.tool()
async def deliver(request_id: str) -> Delivered:
    """Claim the id first, so a repeat waits for the first answer instead of acting again."""
    claimed = db.execute("insert or ignore into deliveries values (?, null)", (request_id,)).rowcount
    if claimed:
        await asyncio.sleep(0.5)
        side_effects.append(request_id)
        db.execute("update deliveries set result=? where request_id=?",
                   (json.dumps({"request_id": request_id, "n": len(side_effects)}), request_id))
    while True:
        row = db.execute("select result from deliveries where request_id=?", (request_id,)).fetchone()
        if row[0]:
            return json.loads(row[0])
        await asyncio.sleep(0.02)


def sign(body: bytes, t: int, secret: str = SECRET) -> str:
    mac = hmac.new(secret.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={t},v1={mac}"


class SignatureGate:
    """Check the bearer secret and the HMAC over the raw body before MCP sees the call."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        body, more = b"", True
        while more:
            msg = await receive()
            body += msg.get("body", b"")
            more = msg.get("more_body", False)
        headers = {k.decode().lower(): v.decode() for k, v in scope["headers"]}
        if not self.valid(headers, body):
            await send({"type": "http.response.start", "status": 401, "headers": []})
            return await send({"type": "http.response.body", "body": b""})
        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, replay, send)

    @staticmethod
    def valid(headers: dict, body: bytes) -> bool:
        if not hmac.compare_digest(headers.get("authorization", ""), f"Bearer {SECRET}"):
            return False
        parts = dict(p.split("=", 1) for p in headers.get("x-simhours-signature", "").split(",") if "=" in p)
        if not parts.get("t", "").isdigit() or abs(time.time() - int(parts["t"])) > MAX_AGE_S:
            return False
        return hmac.compare_digest(sign(body, int(parts["t"])).split("v1=")[1], parts.get("v1", ""))


class SimHoursAuth(httpx2.Auth):
    requires_request_body = True

    def auth_flow(self, request):
        request.headers["Authorization"] = f"Bearer {SECRET}"
        request.headers["X-SimHours-Signature"] = sign(request.content, int(time.time()))
        yield request


async def note_type(response):
    if response.request.method == "POST":
        content_types.add(response.headers.get("content-type", "none"))


async def call(mode: str, tool: str, args: dict | None = None):
    async with httpx2.AsyncClient(auth=SimHoursAuth(), event_hooks={"response": [note_type]}) as http:
        async with Client(streamable_http_client(URL, http_client=http), mode=mode) as c:
            r = await c.call_tool(tool, args or {})
            return c.protocol_version, r.structured_content


async def raw(headers: dict, body: bytes) -> int:
    async with httpx2.AsyncClient() as http:
        base = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
        return (await http.post(URL, content=body, headers=base | headers)).status_code


async def main() -> None:
    allow = TransportSecuritySettings(allowed_hosts=[f"127.0.0.1:{PORT}", PUBLIC_HOST])
    app = SignatureGate(mcp.streamable_http_app(json_response=True, stateless_http=True, transport_security=allow))
    server = uvicorn.Server(uvicorn.Config(app, port=PORT, log_level="error"))
    task = asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.05)

    out: dict = {}
    for mode in ("auto", "legacy"):
        version, result = await call(mode, "describe")
        out[f"client_{mode}"] = {"protocol": version, "ok": result == {"contract_version": "1", "name": "e001"}}

    _, untyped = await call("auto", "describe_untyped")
    out["bare_dict_has_structured_content"] = untyped is not None

    for name, tool in (("retry_while_running", "deliver"), ("control_naive", "deliver_naive")):
        args = {"request_id": name}
        first, retry = await asyncio.gather(call("auto", tool, args), call("legacy", tool, args))
        later = await call("auto", tool, args)
        answers = [first[1], retry[1], later[1]]
        out[name] = {"side_effects": side_effects.count(name),
                     "same_answer": answers[0] is not None and all(x == answers[0] for x in answers)}

    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}}).encode()
    now, bearer = int(time.time()), {"authorization": f"Bearer {SECRET}"}
    good = bearer | {"x-simhours-signature": sign(body, now)}
    out["status_codes"] = {
        "good": await raw(good, body),
        "no_bearer": await raw({"x-simhours-signature": sign(body, now)}, body),
        "no_signature": await raw(bearer, body),
        "wrong_secret": await raw(bearer | {"x-simhours-signature": sign(body, now, "other")}, body),
        "changed_body": await raw(good, body + b" "),
        "stale_by_10_min": await raw(bearer | {"x-simhours-signature": sign(body, now - 600)}, body),
        "public_host_listed": await raw(good | {"host": PUBLIC_HOST}, body),
        "public_host_not_listed": await raw(good | {"host": "other.example.com"}, body),
    }
    out["post_content_types"] = sorted(content_types)
    server.should_exit = True
    await task
    Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


asyncio.run(main())
