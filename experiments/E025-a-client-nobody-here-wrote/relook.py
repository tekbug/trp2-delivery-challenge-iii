"""The check that kept a Fernhall run from going live (python relook.py <run> <check>), looked at again by today's second look, which sees the fields that
the check made up beside a real answer. Then the app that the last repair made, against what the look left of that check (the others had
passed). Writes relook.json."""

import asyncio
import json
import logging
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from harness.__main__ import ANTHROPIC_URL, OPENROUTER_URL, read_env_file  # noqa: E402
from harness.contract import World  # noqa: E402
from harness.gate import ReleaseGate  # noqa: E402
from harness.judge import CheckSuite, Examiner, invented_fields  # noqa: E402
from harness.models import Upstream  # noqa: E402
from harness.mold import Mold  # noqa: E402
from harness.orders import OrderRun  # noqa: E402
from harness.pipeline import DEFAULT_LIVE_MODELS  # noqa: E402
from harness.practice import Sample  # noqa: E402
from harness.products import export_version  # noqa: E402
from harness.store import Caps, Store  # noqa: E402

RUN = ROOT / "var" / "mock" / sys.argv[1]
CHECK = sys.argv[2]


async def main() -> None:
    db = sqlite3.connect(f"file:{RUN / 'harness.db'}?mode=ro", uri=True)
    product, commit = db.execute("select product_id, commit_sha from stages where stage like 'build%' and commit_sha is not null order by rowid desc").fetchone()
    folder = max((RUN / "checks" / product).glob("v*"), key=lambda f: int(f.name[1:]))
    suite = CheckSuite.model_validate_json((folder / "suite.json").read_text())
    calls = json.loads((folder / "runs" / f"{CHECK}-1.json").read_text())["calls"]
    with tempfile.TemporaryDirectory() as tmp:
        app = export_version(RUN / "repos" / product, commit, Path(tmp) / "app")
        mold = Mold.model_validate_json((app / "mold.json").read_text())
        services = json.loads((app / "services.json").read_text())
        samples = [Sample(**s) for s in json.loads((app / "samples.json").read_text())]
        store = Store(Path(tmp) / "h.db")
        store.add_order(run_id="relook", order_id="o1", kind="new_product", product_id=product, client_name="Fernhall Workspace", request_text="",
                        world=World(mcp_url="http://x/mcp", factory_token="relook-factory-token-0001", app_token="relook-app-token-0001"), virtual_now="2027-05-25T09:00:00+01:00", model_gateway=None)
        run = OrderRun(store.order("relook", "o1"), store, Caps(order_usd=1.5))
        examiner = Examiner(upstream=Upstream(os.environ.get("SIMHOURS_MODEL_ANTHROPIC_BASE_URL") or ANTHROPIC_URL, os.environ["ANTHROPIC_API_KEY"]),
                            checks_dir=Path(tmp) / "checks", stop_file=Path(tmp) / "STOP")
        now, told = await examiner.second_look(run, suite=suite, failed={CHECK: calls}, mold=mold, services=services, samples=samples)
        look = json.loads((Path(tmp) / "checks" / product / folder.name / "second_look.json").read_text())[0]
        look_usd = store.stages("relook")[0]["cost_usd"]
        store.close()
        before = {c.id for c in suite.checks}
        only = now.model_copy(update={"checks": [c for c in now.checks if c.id == CHECK or c.id not in before]})
        report = await ReleaseGate().evaluate(suite=only, services=services, repo_path=app, version=folder.name[1:], mold=mold,
                                              model_url=OPENROUTER_URL, model_key=os.environ["OPEN_ROUTER_API_KEY"], model_names=DEFAULT_LIVE_MODELS,
                                              samples=samples)
    result = {"run": RUN.name, "commit": commit, "check": CHECK, "made_up_before": invented_fields([c for c in suite.checks if c.id == CHECK], samples),
              "is_right": look["is_right"], "reason": look["reason"], "told": told.get(CHECK, ""), "look_usd": look_usd,
              "made_up_after": invented_fields([c for c in now.checks if c.id == CHECK], samples),
              "passed": report.passed_count, "total": report.total, "red_now": {r.check_id: r.details[:3] for r in report.results if not r.passed},
              "reading_usd": report.usd}
    (HERE / f"relook-{RUN.name[:15]}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))


logging.disable(logging.INFO)
read_env_file(ROOT / ".env")
asyncio.run(main())
