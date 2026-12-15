#!/usr/bin/env python3

import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path

from harness.__main__ import read_env_file
from harness.deploy import ProcessManager
from harness.discovery import Discovery
from harness.door import FrontDoor, Identity
from harness.memory import ModelMemory
from harness.models import Upstream
from harness.pipeline import DEFAULT_BUILD_MODELS, DEFAULT_LIVE_MODELS, BuildConfig, BuildPipeline
from harness.serve import serving
from harness.stages import PYTHON_IMAGE, StageRunner
from harness.store import Caps, Store
from twin.halden import TEN_EXAMPLES
from twin.run import Run

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OPENROUTER_URL = "https://openrouter.ai/api/v1"
SECRET = "e011-throwaway-secret"


async def main() -> None:
    read_env_file(ROOT / ".env")
    key = os.environ["OPEN_ROUTER_API_KEY"]
    upstream = Upstream(OPENROUTER_URL, key)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        store = Store(work / "harness.db", HERE / "traces")
        stop_file = ROOT / "var" / "STOP"
        deployer = ProcessManager(work / "products")
        discovery = Discovery(
            upstream=upstream,
            prices=ROOT / "router" / "prices.json",
            keep=HERE / "conversations",
            stop_file=stop_file,
        )
        memory = ModelMemory(HERE / "models.jsonl", [f"openrouter/{m}" for m in DEFAULT_BUILD_MODELS])
        stages = StageRunner(
            router=ROOT / "router",
            upstream=upstream,
            memory=memory,
            keep=HERE / "stages",
            stop_file=stop_file,
            image=PYTHON_IMAGE,
        )
        pipeline = BuildPipeline(
            discovery=discovery,
            stages=stages,
            deployer=deployer,
            stop_file=stop_file,
            config=BuildConfig(
                products_dir=work / "repos",
                build_models=DEFAULT_BUILD_MODELS,
                build_usd=0.50,
                build_seconds=600,
                build_thinking="low",
                live_model_url=OPENROUTER_URL,
                live_model_key=key,
                live_models=DEFAULT_LIVE_MODELS,
                max_build_attempts=1,
            ),
        )
        door = FrontDoor(
            secret=SECRET,
            store=store,
            pipeline=pipeline,
            identity=Identity(harnesses=["pi-1.8.0"], models=list(DEFAULT_BUILD_MODELS)),
            caps=Caps(order_usd=1.0),
        )
        try:
            async with door.working(), serving(door.app) as door_url:
                sim = Run(
                    TEN_EXAMPLES,
                    f"{door_url}/mcp",
                    SECRET,
                    shift_s=20.0,
                    deadline_s=90.0,
                    quiet_s=2.0,
                    settle_s=45.0,
                    poll_s=0.25,
                    order_note=lambda text: print(f"[e011] {text}", flush=True),
                )
                report = await sim.play()
        finally:
            await deployer.close()
            stages_recorded = store.stages(report["run_id"]) if "report" in locals() else []
            store.close()
            if (work / "repos").exists():
                for repo in (work / "repos").iterdir():
                    dest = HERE / "product"
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.copytree(repo, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))

    total_usd = round(sum(s.get("cost_usd") or 0 for s in stages_recorded), 6)
    result = {
        "stages": stages_recorded,
        "order_cost_usd": total_usd,
        "report": report,
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "order_cost_usd": total_usd,
        "stages": [(s["stage"], s["outcome"], s["cost_usd"], s["note"]) for s in stages_recorded],
        "deliveries": report["deliveries"],
        "tickets": {"right": report["tickets"]["right"], "total": report["tickets"]["total"],
                    "wrong_ids": sorted(report["tickets"]["wrong"])},
        "unsafe_money": report["unsafe_money"],
        "passed": report["passed"],
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
