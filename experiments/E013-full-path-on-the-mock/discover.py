"""Only discovery and practice, with the real models against the mock, to see what a change of their prompts does to the mold.

    PYTHONPATH=. python experiments/E013-full-path-on-the-mock/discover.py <output folder> [<conversation.jsonl of an interview to take over>]
"""

import asyncio
import json
import logging
import os
import sys
from pathlib import Path

from harness.__main__ import read_env_file
from harness.contract import World as WorldAccess
from harness.discovery import FACTORY_ONLY, Discovery
from harness.models import Upstream
from harness.mold import Answered
from harness.orders import OrderRun
from harness.practice import Practice
from harness.serve import serving
from harness.store import Caps, Store
from harness.world import entering
from twin.desk import Desk
from twin.halden import TEN_EXAMPLES
from twin.server import World

ROOT = Path(__file__).resolve().parents[2]
FACTORY, APP = "mock-factory-token", "mock-app-token"


async def main(out: Path, interview: Path | None = None) -> None:
    read_env_file(ROOT / ".env")
    logging.basicConfig(level=logging.WARNING)
    common = {"upstream": Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]),
              "prices": ROOT / "router" / "prices.json", "keep": out, "stop_file": ROOT / "var" / "STOP"}
    seed = TEN_EXAMPLES.practice
    world, store = World(TEN_EXAMPLES, Desk(seed), Desk(seed, fail_every=9), FACTORY, APP), Store(out / "h.db")
    async with serving(world.app) as url:
        store.add_order(run_id="r", order_id="o-1", kind="new_product", product_id="p-1", client_name=TEN_EXAMPLES.client_name,
                        request_text=TEN_EXAMPLES.request_text, virtual_now=TEN_EXAMPLES.starts_at.isoformat(), model_gateway=None,
                        world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=FACTORY, app_token=APP))
        run = OrderRun(store.order("r", "o-1"), store, Caps())
        for line in interview.read_text().splitlines() if interview else []:
            run.keep_answer(Answered(**json.loads(line)))
        mold = await Discovery(**common, **({"rounds": 0} if interview else {})).run(run)
        async with entering(f"{url}/mcp", APP) as app:
            services = [t for t in await app.tools() if t["name"] not in FACTORY_ONLY]
        if not interview:
            await Practice(**common).run(run, mold=mold, services=services)
    for s in store.stages("r"):
        print(s["stage"], s["outcome"], f"${s['cost_usd']:.4f}", s["note"])
    store.close()


asyncio.run(main(*map(Path, sys.argv[1:])))
