#!/usr/bin/env python3

import asyncio
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from harness.__main__ import read_env_file
from harness.contract import World
from harness.memory import ModelMemory
from harness.orders import OrderRun
from harness.stages import AgentStage, StageRunner, Upstream
from harness.store import Caps, Store

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E008 = ROOT / "experiments" / "E008-small-real-build"
MODELS = ("z-ai/glm-5.3:free", "z-ai/glm-5.3", "google/gemini-4-neon")
SHARE_USD = 0.25


def e008_check():
    spec = importlib.util.spec_from_file_location("e008", E008 / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


async def main() -> None:
    read_env_file(ROOT / ".env")
    with tempfile.TemporaryDirectory() as tmp:
        product = Path(tmp).resolve() / "product"
        shutil.copytree(E008 / "project", product)
        subprocess.run("git init -q && git add -A && git -c user.name=x -c user.email=x@x commit -qm start", shell=True, cwd=product, check=True)
        store = Store(Path(tmp) / "harness.db", HERE / "traces")
        world = World(mcp_url="http://unused.invalid/mcp", factory_token="unused-factory-token", app_token="unused-app-token")
        store.add_order(run_id="e009", order_id="order-1", kind="new_product", product_id="tool-library", client_name="A tool library",
                        request_text=(E008 / "order.txt").read_text(), world=world, virtual_now="2026-12-15T09:00:00Z", model_gateway=None)
        run = OrderRun(store.order("e009", "order-1"), store, Caps())
        runner = StageRunner(router=ROOT / "router", upstream=Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]),
                             memory=ModelMemory(HERE / "models.jsonl", [f"openrouter/{m}" for m in MODELS]), keep=HERE / "runs",
                             stop_file=ROOT / "var" / "STOP")
        work = await runner.run(run, AgentStage("build", (E008 / "order.txt").read_text(), SHARE_USD, MODELS), product)
        result = {"stage": vars(work), "recorded": store.stages("e009"), "hidden_checks": e008_check()(product)}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
