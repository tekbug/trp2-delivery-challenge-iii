"""The control that must fail: a second look at checks that are red because the app is wrong. Each of them must stand.

The wrong apps are four of the planted bugs of E015's version 2, from `planted.json`. Reads `var/`, writes only beside this file. About 10 cents.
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
from harness.planted import bugs_in  # noqa: E402
from harness.practice import Sample  # noqa: E402
from harness.products import export_version  # noqa: E402
from harness.store import Store  # noqa: E402

PRODUCT = "halden-trail-386e2164"
CHECKS_BY_LINE = {8: ("c6", "n5"), 11: ("n2",), 114: ("n1",), 288: ("c1",)}


async def main() -> None:
    read_env_file(ROOT / ".env")
    folder = ROOT / "var" / "checks" / PRODUCT / "v2"
    whole, commit = CheckSuite.model_validate_json((folder / "suite.json").read_text()), json.loads((folder / "planted.json").read_text())["commit"]
    failed, wrong_apps, reading_usd = {}, {}, 0.0
    with tempfile.TemporaryDirectory() as tmp:
        app = export_version(ROOT / "var" / "repos" / PRODUCT, commit, Path(tmp) / "app")
        services, samples = json.loads((app / "services.json").read_text()), [Sample(**s) for s in json.loads((app / "samples.json").read_text())]
        mold = Mold.model_validate_json((app / "mold.json").read_text())
        for bug in bugs_in((app / "rules.py").read_text()):
            if not (ids := CHECKS_BY_LINE.pop(bug.line, None)):
                continue
            (app / "rules.py").write_text(bug.source)
            report = await ReleaseGate().evaluate(suite=whole.model_copy(update={"checks": [c for c in whole.checks if c.id in ids]}), services=services, repo_path=app,
                                                  version="2", mold=mold, model_url=OPENROUTER_URL, model_key=os.environ["OPEN_ROUTER_API_KEY"],
                                                  model_names=DEFAULT_LIVE_MODELS, samples=samples)
            reading_usd += report.usd
            red = {r.check_id: r.calls for r in report.results if not r.passed}
            failed |= red
            wrong_apps[f"line {bug.line}: {bug.was} -> {bug.now}"] = sorted(red)
        store = Store(Path(tmp) / "h.db")
        kept = Store(ROOT / "var" / "harness.db")
        order = next(o for o in kept.orders_of(PRODUCT) if o.kind == "change")
        kept.close()
        store.add_order(run_id=order.run_id, order_id=order.order_id, kind="new_product", product_id=PRODUCT, client_name=order.client_name, request_text="",
                        world=order.world, virtual_now=order.virtual_now, model_gateway=None)
        examiner = Examiner(upstream=Upstream(ANTHROPIC_URL, os.environ["ANTHROPIC_API_KEY"]), checks_dir=Path(tmp) / "checks", stop_file=ROOT / "var" / "STOP",
                            builder_models=DEFAULT_BUILD_MODELS, look_usd=0.16)
        _, told = await examiner.second_look(OrderRun(store.order(order.run_id, order.order_id), store), suite=whole, failed=failed, mold=mold, services=services,
                                             samples=samples)
        stage = store.stages(order.run_id)[-1]
        looks = json.loads((Path(tmp) / "checks" / PRODUCT / f"v{whole.version}" / "second_look.json").read_text())
        store.close()
    result = {"wrong_apps": wrong_apps, "red": sorted(failed), "stand": [x["check"] for x in looks if x["is_right"]], "excused": [x["check"] for x in looks if not x["is_right"]],
              "the_builder_hears": told, "reasons": {x["check"]: x["reason"] for x in looks}, "refused": {x["check"]: x["refused"] for x in looks if "refused" in x},
              "second_look": {k: stage[k] for k in ("outcome", "cost_usd", "note")}, "reading_usd": round(reading_usd, 6)}
    (Path(__file__).parent / "control.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
