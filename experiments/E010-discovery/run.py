#!/usr/bin/env python3

import argparse
import asyncio
import json
import logging
import os
import secrets
import sys
import tempfile
import time
from pathlib import Path

from harness.__main__ import read_env_file
from harness.contract import World as WorldAccess
from harness.discovery import Discovery
from harness.models import Upstream
from harness.orders import OrderRun
from harness.serve import serving
from harness.store import Caps, Store
from twin.desk import Desk, Seed
from twin.halden import SHIFT
from twin.score import facts_found
from twin.server import World

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))


def clients() -> dict:
    from second_client import SCENARIO

    return {"halden": SHIFT, "second": SCENARIO}


async def main(args: argparse.Namespace) -> None:
    read_env_file(ROOT / ".env")
    logging.disable(logging.INFO)
    scenario = clients()[args.client]
    factory, app = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    world = World(scenario, Desk(Seed([], [], {})), Desk(Seed([], [], {})), factory, app)
    world.order_id = "build"
    with tempfile.TemporaryDirectory() as tmp:
        store = Store(Path(tmp) / "harness.db", HERE / "traces" / args.name)
        async with serving(world.app) as url:
            store.add_order(run_id=args.name, order_id="build", kind="new_product", product_id=scenario.name, client_name=scenario.client_name,
                            request_text=scenario.request_text, virtual_now=scenario.starts_at.isoformat(), model_gateway=None,
                            world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=factory, app_token=app))
            stage = Discovery(upstream=Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]),
                              prices=ROOT / "router" / "prices.json", keep=HERE / "runs" / args.name, stop_file=ROOT / "var" / "STOP",
                              most_usd=args.usd, mold_usd=args.mold_usd, effort=args.effort)
            started = time.monotonic()
            problem, mold = "", None
            try:
                mold = await stage.run(OrderRun(store.order(args.name, "build"), store, Caps()))
            except Exception as e:
                problem = f"{type(e).__name__}: {e}"
        row = store.stages(args.name)[-1]
    result = {"client": scenario.client_name, "problem": problem, "seconds": round(time.monotonic() - started),
              "share_usd": args.usd, "effort": args.effort, "cost_usd": row["cost_usd"], "outcome": row["outcome"], "note": row["note"],
              "questions": len(world.asked)} | facts_found(scenario, world.asked, [w.words for s in mold.statements for w in s.said] if mold else [])
    (HERE / "runs" / args.name / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("client", choices=["halden", "second"])
    parser.add_argument("name")
    parser.add_argument("--usd", type=float, default=0.15)
    parser.add_argument("--mold-usd", type=float, default=0.08)
    parser.add_argument("--effort", default="low")
    asyncio.run(main(parser.parse_args()))
