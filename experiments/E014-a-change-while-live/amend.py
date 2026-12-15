"""Only the first step of a change, with real models on the mock: amend.py <mold.json of the live app> <output folder>"""
import asyncio
import json
import os
import sys
from functools import partial
from pathlib import Path

from harness.__main__ import OPENROUTER_URL, ROOT, read_env_file
from harness.change import Amendment
from harness.contract import World as Access
from harness.discovery import Discovery
from harness.models import Upstream
from harness.mold import Mold
from harness.orders import OrderRun
from harness.products import what_changed
from harness.serve import serving
from harness.store import Caps, Store
from twin.desk import Desk
from twin.halden import CHANGE, CHANGE_AT, PRACTICE, SHIFT
from twin.server import World

FACTORY, APP = "factory-token-for-the-mock-only", "app-token-for-the-mock-only"


async def main(mold_file: Path, out: Path) -> None:
    read_env_file(ROOT / ".env")
    out.mkdir(parents=True)
    world = World(SHIFT, Desk(PRACTICE), Desk(PRACTICE), FACTORY, APP)
    world.order_id = "halden-trail-change"
    store = Store(out / "harness.db")
    discovery = Discovery(upstream=Upstream(OPENROUTER_URL, os.environ["OPEN_ROUTER_API_KEY"]), prices=ROOT / "router" / "prices.json", keep=out, stop_file=out / "STOP")
    async with serving(world.app) as url:
        store.add_order(run_id="amend", order_id="halden-trail-change", kind="change", product_id="halden", client_name=SHIFT.client_name, request_text=CHANGE,
                        virtual_now=SHIFT.virtual(CHANGE_AT).isoformat(), model_gateway=None, world=Access(mcp_url=f"{url}/mcp", factory_token=FACTORY, app_token=APP))
        run = OrderRun(store.order("amend", "halden-trail-change"), store, Caps())
        mold = await discovery.run(run, partial(Amendment, old=Mold.model_validate_json(mold_file.read_text())))
    (out / "CHANGE.md").write_text(what_changed(mold))
    stage, = store.stages("amend")
    print(json.dumps({k: stage[k] for k in ("outcome", "cost_usd", "tokens_in", "tokens_out", "note")} | {"seconds": round(stage["finished_at"] - stage["started_at"])}, indent=1))
    print((out / "CHANGE.md").read_text())


asyncio.run(main(Path(sys.argv[1]), Path(sys.argv[2])))
