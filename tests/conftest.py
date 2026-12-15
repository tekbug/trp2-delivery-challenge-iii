import asyncio
from contextlib import asynccontextmanager

import pytest
from starlette.applications import Starlette
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from harness.channel import Channel
from harness.contract import Release
from harness.door import FrontDoor
from harness.store import Caps, Store
from twin.caller import calling
from twin.relay import RelayServer
from harness.relay import Relay
from harness.serve import serving

SECRET = "registration-secret-for-tests"
RELAY_KEY = "swrelay.v1.agent.key-value"
NOW = "2026-12-14T09:00:00-07:00"
WORLD = {"mcp_url": "http://world.test/mcp", "factory_token": "factory-token-value", "app_token": "app-token-value",
         "expires_at": "2026-12-16T00:00:00Z"}


@pytest.fixture
def anyio_backend():
    return "asyncio"


class Product:
    def __init__(self, takes_s: float = 0.0, fail_first: int = 0):
        self.seen: list[str] = []
        self.takes_s = takes_s
        self.fail_first = fail_first
        self.app = Starlette(routes=[Route("/deliver", self._deliver, methods=["POST"])])

    async def _deliver(self, request):
        body = await request.json()
        if self.fail_first > 0:
            self.fail_first -= 1
            return Response(status_code=503)
        self.seen.append(body["request_id"])
        await asyncio.sleep(self.takes_s)
        return JSONResponse({"status": "handled", "summary": f"did {body['payload'].get('do', 'nothing')}"})


def release(product_id: str, version: str) -> Release:
    return Release(product_id=product_id, version=version, repo_url="https://example.test/repo", commit_sha="c" * 40,
                   notes="")


def releasing(url: str, version: str = "1"):
    async def pipeline(run):
        run.at("deploying", "release")
        run.go_live(release(run.order.product_id, version), url)

    return pipeline


@asynccontextmanager
async def open_door(tmp_path, pipeline, caps=Caps(), **channel_options):
    store = Store(tmp_path / "harness.db", tmp_path / "traces")
    door = FrontDoor(secret=SECRET, store=store, pipeline=pipeline, caps=caps,
                     channel=Channel(store, **{"first_pause_s": 0.02, "longest_pause_s": 0.1} | channel_options))
    async with serving(door.app) as url, door.working():
        door.url = f"{url}/mcp"
        yield door
    store.close()


@asynccontextmanager
async def relayed(door, sim=None, **options):
    sim = sim or RelayServer(RELAY_KEY)
    async with serving(sim.app) as url:
        relay = Relay(door, f"{url}/mcp", options.pop("key", RELAY_KEY), **{"wait_s": 1, "pause_s": 0.05, "longest_pause_s": 0.2} | options)
        running = asyncio.create_task(relay.run())
        try:
            yield sim
        finally:
            running.cancel()
            await asyncio.gather(running, return_exceptions=True)


def order(order_id="order-1", run_id="run-1", **changes):
    return {"order_id": order_id, "run_id": run_id, "kind": "new_product", "client_name": "Halden Trail",
            "request_text": "We want refunds that follow our policy.", "world": WORLD, "virtual_now": NOW} | changes


async def until(check, within_s: float = 5.0):
    async with asyncio.timeout(within_s):
        while not (value := await check()):
            await asyncio.sleep(0.01)
        return value


async def until_state(caller, state, order_id="order-1"):
    async def check():
        status = await caller.call("order_status", order_id=order_id)
        return status if status["state"] == state else None

    return await until(check)


async def live_product(caller, **changes) -> str:
    submitted = await caller.call("submit_order", **order(**changes))
    await until_state(caller, "live", changes.get("order_id", "order-1"))
    return submitted["product_id"]


def call_in(door, mode="auto"):
    return calling(door.url, SECRET, mode)
