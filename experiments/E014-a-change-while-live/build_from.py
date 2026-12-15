"""One build, without the interview and the examiner: an app from a mold, services and answers that we already have.

    PYTHONPATH=. python experiments/E014-a-change-while-live/build_from.py <mold.json> <kept mock run> <output folder>
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from harness.__main__ import ROOT, read_env_file
from harness.contract import World
from harness.memory import ModelMemory
from harness.models import Upstream
from harness.mold import Mold
from harness.orders import OrderRun
from harness.pipeline import BUILD_PROMPT, DEFAULT_BUILD_MODELS
from harness.practice import Sample
from harness.products import prepare_product_repo, verify_product_tests
from harness.stages import PYTHON_IMAGE, AgentStage, StageRunner
from harness.store import Caps, Store


async def main(mold_file: Path, kept: Path, out: Path) -> None:
    read_env_file(ROOT / ".env")
    out.mkdir(parents=True, exist_ok=True)
    mold = Mold.model_validate_json(mold_file.read_text())
    before = Store(kept / "harness.db")
    first = before.orders_of(before.products_ordered()[0])[0]
    samples = [Sample(**s) for s in before.kept(first, "samples")["samples"]]
    before.close()
    services = json.loads(next(kept.glob("repos/*/services.json")).read_text())
    repo = (out / "product").resolve()
    prepare_product_repo(repo, mold=mold, services=services, samples=samples)
    store = Store(out / "harness.db", out / "traces")
    store.add_order(run_id="r", order_id="o-1", kind="new_product", product_id="p-1", client_name=mold.client_name, request_text="A kept mold.",
                    world=World(mcp_url="http://unused", factory_token="unused", app_token="unused"), virtual_now="2026-12-14T09:00:00+00:00", model_gateway=None)
    stages = StageRunner(router=ROOT / "router", upstream=Upstream("https://openrouter.ai/api/v1", os.environ["OPEN_ROUTER_API_KEY"]),
                         memory=ModelMemory(out / "models.jsonl", [f"openrouter/{m}" for m in DEFAULT_BUILD_MODELS]), keep=out / "stages",
                         stop_file=ROOT / "var" / "STOP", image=PYTHON_IMAGE)
    work = await stages.run(OrderRun(store.order("r", "o-1"), store, Caps()), AgentStage("build", BUILD_PROMPT, 0.50, DEFAULT_BUILD_MODELS), repo)
    print(work.outcome, f"${work.cost_usd:.4f}", work.note or "no note", work.commit_sha, verify_product_tests(repo))
    store.close()


asyncio.run(main(*map(Path, sys.argv[1:])))
