"""E002: does the harness work behind a public https address, and does a restart keep the address and the order?

    .venv/bin/python experiments/E002-public-address/probe.py

Needs `cloudflared`. It opens a temporary public address for about a minute, guarded by a throwaway secret, and closes it.
The world is our own small one, on this machine. Sim Hours is not involved.
"""

import asyncio
import json
import os
import re
import secrets
import signal
import socket
import statistics
import sys
import tempfile
import time
from pathlib import Path

import httpx2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from harness.serve import serving  # noqa: E402
from twin.caller import calling  # noqa: E402
from twin.world import SmallWorld  # noqa: E402

NOW = "2026-12-14T09:00:00-07:00"
SECRET = secrets.token_hex(24)
# A new name reaches DNS servers unevenly. Looked up too early, it is remembered as missing: see the README.
DNS_WAIT_S = 15


async def start_harness(port: int, work: str) -> asyncio.subprocess.Process:
    env = os.environ | {"SIMHOURS_REGISTRATION_SECRET": SECRET, "SIMHOURS_WORKDIR": work, "PORT": str(port)}
    process = await asyncio.create_subprocess_exec(sys.executable, "-m", "harness", "contract-check", cwd=ROOT, env=env,
                                                   stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
    await until_up(f"http://127.0.0.1:{port}/health")
    return process


async def until_up(url: str, within_s: float = 60) -> float:
    started = time.monotonic()
    last = "no answer yet"
    async with httpx2.AsyncClient(timeout=5) as http:
        while time.monotonic() - started < within_s:
            try:
                response = await http.get(url)
                if response.status_code == 200:
                    return time.monotonic() - started
                last = f"HTTP {response.status_code}"
            except httpx2.HTTPError as e:
                last = f"{type(e).__name__}: {e}"
            await asyncio.sleep(0.5)
    raise RuntimeError(f"{url.split('.', 1)[-1]} did not come up in {within_s:.0f} s. Last: {last}")


async def open_tunnel(port: int) -> tuple[asyncio.subprocess.Process, str]:
    process = await asyncio.create_subprocess_exec("cloudflared", "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{port}",
                                                   stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
    url = ""
    async with asyncio.timeout(60):
        while line := (await process.stderr.readline()).decode():
            if found := re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line):
                url = found.group(0)
            if url and "Registered tunnel connection" in line:
                break
    if not url:
        raise RuntimeError("cloudflared ended without an address")

    async def drain():
        while await process.stderr.readline():
            pass

    process.drain = asyncio.create_task(drain())
    return process, url


async def timed(awaitable) -> tuple[float, dict]:
    started = time.monotonic()
    value = await awaitable
    return time.monotonic() - started, value


async def until_live(sim, order_id: str) -> dict:
    async with asyncio.timeout(30):
        while (status := await sim.call("order_status", order_id=order_id))["state"] != "live":
            if status["state"] == "failed":
                raise RuntimeError(status["note"])
            await asyncio.sleep(0.2)
        return status


async def main() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    world = SmallWorld("factory-token", "app-token")
    result: dict = {}
    harness = tunnel = None
    with tempfile.TemporaryDirectory() as work:
        try:
            # The same order as registering: the address exists before the harness does.
            tunnel, public = await open_tunnel(port)
            await asyncio.sleep(DNS_WAIT_S)
            harness = await start_harness(port, work)
            result["seconds until the new address answered"] = round(await until_up(f"{public}/health"), 1)
            url = f"{public}/mcp"
            async with httpx2.AsyncClient(timeout=10) as http:
                result["unsigned call from outside"] = (await http.post(url, json={})).status_code
            async with serving(world.app) as world_url:
                order = {"run_id": "run-1", "client_name": "Probe", "request_text": "Nothing real.", "virtual_now": NOW,
                         "world": {"mcp_url": f"{world_url}/mcp", "factory_token": "factory-token", "app_token": "app-token",
                                   "expires_at": "2026-12-15T00:00:00Z"}}
                for mode in ("auto", "legacy"):
                    async with calling(url, SECRET, mode) as sim:
                        result[f"describe, MCP {sim.protocol}"] = (await sim.call("describe"))["contract_version"]
                async with calling(url, SECRET) as sim:
                    took, submitted = await timed(sim.call("submit_order", order_id="o-1", kind="new_product", **order))
                    result["submit_order seconds"] = round(took, 2)
                    before = await until_live(sim, "o-1")
                    pid = submitted["product_id"]

                    async def send(n: int):
                        return await timed(sim.call("deliver", product_id=pid, request_id=f"r-{n}", kind="ticket.created",
                                                    virtual_now=NOW, payload={}))

                    sent = await asyncio.gather(*(send(n) for n in range(40)))
                    result["40 deliveries at once, answered"] = sum(a["request_id"] == f"r-{n}" for n, (_, a) in enumerate(sent))
                    result["their median and slowest seconds"] = [round(statistics.median(t for t, _ in sent), 2),
                                                                  round(max(t for t, _ in sent), 2)]
                harness.send_signal(signal.SIGKILL)
                await harness.wait()
                async with httpx2.AsyncClient(timeout=10) as http:
                    result["status while the harness is down"] = (await http.get(f"{public}/health")).status_code
                harness = await start_harness(port, work)
                result["seconds until the same address answered again"] = round(await until_up(f"{public}/health"), 1)
                async with calling(url, SECRET) as sim:
                    result["order kept after a kill"] = await sim.call("order_status", order_id="o-1") == before
                    _, again = await send_again(sim, pid)
                    result["first answer kept after a kill"] = again == sent[0][1]
                    await sim.call("submit_order", order_id="c-1", kind="change", product_id=pid, **order)
                    result["version after the change"] = (await until_live(sim, "c-1"))["release"]["version"]
            result["calls the world received"] = [name for name, _ in world.calls]
        finally:
            for process in (harness, tunnel):
                if process and process.returncode is None:
                    process.terminate()
                    await process.wait()
    print(json.dumps(result, indent=2))
    (Path(__file__).parent / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    good = (result["unsigned call from outside"] == 401 and result["40 deliveries at once, answered"] == 40
            and result["order kept after a kill"] and result["first answer kept after a kill"]
            and result["calls the world received"] == ["mark_build_complete", "report_change_live"])
    print("PASS" if good else "FAIL")
    return 0 if good else 1


async def send_again(sim, pid: str):
    return await timed(sim.call("deliver", product_id=pid, request_id="r-0", kind="ticket.created", virtual_now=NOW, payload={}))


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
