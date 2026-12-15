#!/usr/bin/env python3

import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path

from harness.__main__ import ANTHROPIC_URL, OPENROUTER_URL, read_env_file
from harness.contract import World
from harness.gate import ReleaseGate
from harness.judge import CheckSuite, Examiner
from harness.models import OPUS_MODEL, Upstream
from harness.mold import Mold
from harness.orders import OrderRun
from harness.pipeline import DEFAULT_BUILD_MODELS, DEFAULT_LIVE_MODELS
from harness.products import prepare_product_repo
from harness.store import Caps, Store

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E011_PRODUCT = ROOT / "experiments" / "E011-first-full-build" / "product"
E011_CONV = ROOT / "experiments" / "E011-first-full-build" / "conversations" / "halden-trail-b6681871" / "examples-build" / "conversation.md"


async def main() -> None:
    read_env_file(ROOT / ".env")
    anth_key = os.environ["ANTHROPIC_API_KEY"]
    or_key = os.environ["OPEN_ROUTER_API_KEY"]

    mold = Mold.model_validate_json((E011_PRODUCT / "mold.json").read_text(encoding="utf-8"))
    services = json.loads((E011_PRODUCT / "services.json").read_text(encoding="utf-8"))
    conversation_md = E011_CONV.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        store = Store(work / "harness.db", HERE / "traces")
        store.add_order(
            run_id="e012",
            order_id="e012-order",
            kind="new_product",
            product_id=mold.product_id,
            client_name=mold.client_name,
            request_text="E012 examiner verification.",
            world=World(mcp_url="http://unused.invalid/mcp", factory_token="unused-f", app_token="unused-a"),
            virtual_now="2026-12-15T09:00:00Z",
            model_gateway=None,
        )
        run = OrderRun(store.order("e012", "e012-order"), store, Caps())
        examiner = Examiner(
            upstream=Upstream(ANTHROPIC_URL, anth_key),
            checks_dir=HERE / "checks",
            stop_file=ROOT / "var" / "STOP",
            model=OPUS_MODEL,
            builder_models=DEFAULT_BUILD_MODELS,
            most_usd=0.30,
        )
        checks_path = HERE / "checks" / mold.product_id / "v1"
        saved_suite = checks_path / "suite.json"
        if saved_suite.exists():
            suite = CheckSuite.model_validate_json(saved_suite.read_text(encoding="utf-8"))
            calls_log = [json.loads(line) for line in (checks_path / "calls.jsonl").read_text().splitlines() if line.strip()]
            stages = [{"stage": "judge", "model": suite.examiner_model, "outcome": "passed",
                       "cost_usd": round(sum(c.get("usd") or 0 for c in calls_log), 6),
                       "tokens_in": sum(c.get("prompt") or 0 for c in calls_log),
                       "tokens_out": sum(c.get("output") or 0 for c in calls_log),
                       "seconds": sum(c.get("seconds") or 0 for c in calls_log)}]
        else:
            suite, checks_path = await examiner.write_suite(
                run, mold=mold, conversation_md=conversation_md, services=services, version=1,
            )
            stages = store.stages("e012")

        gate = ReleaseGate(money_repeats=2, delivery_timeout_s=45.0)

        # Control 1: untouched starter app MUST fail!
        starter_repo = work / "starter"
        prepare_product_repo(starter_repo, mold=mold, services=services)
        starter_report = await gate.evaluate(
            suite=suite, services=services, repo_path=starter_repo, version="1", mold=mold,
            model_url=OPENROUTER_URL, model_key=or_key, model_names=DEFAULT_LIVE_MODELS,
            keep_dir=HERE / "checks" / "control-starter",
        )

        # Control 2: E011's real generated app (before fix loop)
        e011_repo = work / "e011"
        shutil.copytree(E011_PRODUCT, e011_repo)
        e011_report = await gate.evaluate(
            suite=suite, services=services, repo_path=e011_repo, version="1", mold=mold,
            model_url=OPENROUTER_URL, model_key=or_key, model_names=DEFAULT_LIVE_MODELS,
            keep_dir=HERE / "checks" / "e011-product",
        )

        store.close()

    result = {
        "examiner_stage": stages,
        "checks_written": len(suite.checks),
        "money_moving_checks": sum(c.moves_money for c in suite.checks),
        "safety_checks": sum(c.is_safety for c in suite.checks),
        "checks_path": str(checks_path.relative_to(ROOT)),
        "starter_control": {
            "passed": starter_report.passed,
            "passed_count": starter_report.passed_count,
            "total": starter_report.total,
        },
        "e011_product": {
            "passed": e011_report.passed,
            "passed_count": e011_report.passed_count,
            "total": e011_report.total,
            "uncovered_rules": e011_report.uncovered_rules,
            "symptoms": e011_report.symptoms,
        },
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
