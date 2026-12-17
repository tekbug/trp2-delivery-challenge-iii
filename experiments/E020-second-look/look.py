"""Give the examiner a second look at the two checks that were red in E019, and run the stopped version against what it sends back.

The control is `n6`: there the app was wrong, so the check must stand. Both are shown with the calls of the app before its repair.
Reads the kept run in `var/`, writes only beside this file. About 5 cents.
"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from harness.__main__ import ANTHROPIC_URL, OPENROUTER_URL, read_env_file  # noqa: E402
from harness.gate import ReleaseGate  # noqa: E402
from harness.judge import CheckSuite, Examiner  # noqa: E402
from harness.models import Upstream  # noqa: E402
from harness.mold import Mold  # noqa: E402
from harness.orders import OrderRun  # noqa: E402
from harness.pipeline import DEFAULT_BUILD_MODELS, DEFAULT_LIVE_MODELS  # noqa: E402
from harness.practice import Sample  # noqa: E402
from harness.products import export_version  # noqa: E402
from harness.store import Store  # noqa: E402

PRODUCT = "halden-trail-b82a63b2"
BEFORE_THE_REPAIR, STOPPED_VERSION = "7305f3e", "c94a6a4"
RED = ("n6", "n7")


async def main() -> None:
    read_env_file(ROOT / ".env")
    here = Path(__file__).parent
    kept = Store(ROOT / "var" / "harness.db")
    order = next(o for o in kept.orders_of(PRODUCT) if o.kind == "change")
    mold, whole = kept.mold(order), CheckSuite(**kept.kept(order, "suite"))
    samples = [Sample(**s) for s in kept.kept(order, "samples")["samples"]]
    kept.close()
    assert isinstance(mold, Mold)
    suite = whole.model_copy(update={"checks": [c for c in whole.checks if c.id in RED]})
    gate, usd = ReleaseGate(), 0.0
    with tempfile.TemporaryDirectory() as tmp:
        store = Store(Path(tmp) / "h.db")
        store.add_order(run_id=order.run_id, order_id=order.order_id, kind="new_product", product_id=PRODUCT, client_name=order.client_name,
                        request_text="", world=order.world, virtual_now=order.virtual_now, model_gateway=None)
        run = OrderRun(store.order(order.run_id, order.order_id), store)

        async def through_the_gate(commit: str, checks: CheckSuite):
            app = export_version(ROOT / "var" / "repos" / PRODUCT, commit, Path(tmp) / commit)
            return await gate.evaluate(suite=checks, services=json.loads((app / "services.json").read_text()), repo_path=app, version="2", mold=mold,
                                       model_url=OPENROUTER_URL, model_key=os.environ["OPEN_ROUTER_API_KEY"], model_names=DEFAULT_LIVE_MODELS, samples=samples)

        before = await through_the_gate(BEFORE_THE_REPAIR, suite)
        usd += before.usd
        failed = {r.check_id: r.calls for r in before.results if not r.passed}
        examiner = Examiner(upstream=Upstream(ANTHROPIC_URL, os.environ["ANTHROPIC_API_KEY"]), checks_dir=Path(tmp) / "checks", stop_file=ROOT / "var" / "STOP",
                            builder_models=DEFAULT_BUILD_MODELS)
        services = json.loads((ROOT / "var" / "repos" / PRODUCT / "services.json").read_text())
        corrected, told = await examiner.second_look(run, suite=suite, failed=failed, mold=mold, services=services, samples=samples)
        stage = store.stages(order.run_id)[-1]
        after = await through_the_gate(STOPPED_VERSION, corrected)
        usd += after.usd
        record = json.loads((Path(tmp) / "checks" / PRODUCT / f"v{suite.version}" / "second_look.json").read_text())
        record = [{k: v for k, v in look.items() if k not in ("was", "instead")} | {"instead": [c["title"] for c in look.get("instead", [])]} for look in record]
        store.close()
    result = {"red_before_the_repair": sorted(failed), "second_look": {k: stage[k] for k in ("outcome", "cost_usd", "tokens_in", "tokens_out", "note")},
              "looks": record, "the_builder_hears": told, "stopped_version": {r.check_id: {"passed": r.passed, "details": r.details} for r in after.results}, "reading_usd": round(usd, 6)}
    (here / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
