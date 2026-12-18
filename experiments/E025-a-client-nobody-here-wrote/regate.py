"""The kept checks of the second Fernhall run, tidied by today's code, against the app that its first build made. Writes regate.json. Only the app's reading costs money."""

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

from harness.__main__ import OPENROUTER_URL, read_env_file  # noqa: E402
from harness.gate import ReleaseGate  # noqa: E402
from harness.judge import CheckSuite, tidied  # noqa: E402
from harness.mold import Mold  # noqa: E402
from harness.pipeline import DEFAULT_LIVE_MODELS  # noqa: E402
from harness.practice import Sample  # noqa: E402
from harness.products import export_version  # noqa: E402

RUN = ROOT / "var" / "mock" / sys.argv[1]


async def main() -> None:
    db = sqlite3.connect(f"file:{RUN / 'harness.db'}?mode=ro", uri=True)
    product, commit = db.execute("select product_id, commit_sha from stages where stage = 'build' and outcome = 'passed'").fetchone()
    folder = RUN / "checks" / product / "v1"
    before = json.loads((folder / "gate_result.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        app = export_version(RUN / "repos" / product, commit, Path(tmp) / "app")
        mold = Mold.model_validate_json((app / "mold.json").read_text())
        suite = CheckSuite.model_validate_json((folder / "suite.json").read_text())
        changed = [c.id for c in suite.checks if tidied(c, mold) != c]
        suite.checks = [tidied(c, mold) for c in suite.checks]
        report = await ReleaseGate().evaluate(suite=suite, services=json.loads((app / "services.json").read_text()), repo_path=app, version="1", mold=mold,
                                              model_url=OPENROUTER_URL, model_key=os.environ["OPEN_ROUTER_API_KEY"], model_names=DEFAULT_LIVE_MODELS,
                                              samples=[Sample(**s) for s in json.loads((app / "samples.json").read_text())])
    result = {"run": RUN.name, "commit": commit, "red_before": [r["check_id"] for r in before["results"] if not r["passed"]], "tidied": changed,
              "passed": report.passed_count, "total": report.total, "red_now": {r.check_id: r.details[:3] for r in report.results if not r.passed}, "reading_usd": report.usd}
    (HERE / "regate.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))


logging.disable(logging.INFO)
read_env_file(ROOT / ".env")
asyncio.run(main())
