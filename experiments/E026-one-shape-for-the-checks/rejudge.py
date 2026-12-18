"""Today's judge, with its one shape, writes the checks again for the rules of a run that is over, with the money it had then. Then the app
that the run's first build made, which had known mistakes, against those checks. Writes rejudge.json, suite.json and coverage.json beside it.

python rejudge.py <run in var/mock> <commit of the first build>

The handbook's pages are added to what practice read then, as today's practice reads them: only the practice copy of the client is touched."""

import asyncio
import json
import logging
import os
import shutil
import sqlite3
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from harness.__main__ import ANTHROPIC_URL, OPENROUTER_URL, read_env_file  # noqa: E402

from harness.gate import ReleaseGate  # noqa: E402
from harness.judge import REQUIRED_KINDS, Examiner  # noqa: E402
from harness.models import Upstream  # noqa: E402
from harness.mold import Conversation, Mold  # noqa: E402
from harness.orders import OrderRun  # noqa: E402
from harness.pipeline import DEFAULT_LIVE_MODELS  # noqa: E402
from harness.practice import Sample, read_what_needs_no_id  # noqa: E402
from harness.products import export_version  # noqa: E402
from harness.store import Caps, Store  # noqa: E402
from twin.fernhall import FERNHALL, FernhallDesk  # noqa: E402

RUN = ROOT / "var" / "mock" / sys.argv[1]
FIRST_BUILD = sys.argv[2]


class PracticeCopy:
    def __init__(self) -> None:
        self.desk = FernhallDesk(FERNHALL.practice)

    async def call(self, tool, **args):
        return await getattr(self.desk, tool)(**args)


async def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(RUN / "harness.db", Path(tmp) / "h.db")
        db = sqlite3.connect(Path(tmp) / "h.db")
        run_id, order_id = db.execute("select run_id, order_id from orders").fetchone()
        spent, before_judge = db.execute("select sum(cost_usd), sum(case when stage in ('discovery', 'practice') then cost_usd else 0 end) "
                                         "from stages where order_id = ?", (order_id,)).fetchone()
        db.close()
        app = export_version(next((RUN / "repos").iterdir()), FIRST_BUILD, Path(tmp) / "app")
        mold = Mold.model_validate_json((app / "mold.json").read_text())
        services = json.loads((app / "services.json").read_text())
        samples = [Sample(**s) for s in json.loads((app / "samples.json").read_text())]
        pages = [s for s in await read_what_needs_no_id(PracticeCopy(), [s for s in services if s["name"] == "handbook"]) if s.args]
        samples += pages
        store = Store(Path(tmp) / "h.db")
        run = OrderRun(store.order(run_id, order_id), store, Caps(order_usd=1.5 + spent - before_judge))
        talk = Conversation(run.order.client_name, run.order.request_text, {}, run.answers()).script()
        examiner = Examiner(upstream=Upstream(os.environ.get("SIMHOURS_MODEL_ANTHROPIC_BASE_URL") or ANTHROPIC_URL, os.environ["ANTHROPIC_API_KEY"]),
                            checks_dir=Path(tmp) / "checks", stop_file=Path(tmp) / "STOP")
        suite, dest = await examiner.write_suite(run, mold=mold, conversation=talk, services=services, samples=samples, version=1)
        judged = [s for s in store.stages(run_id) if s["stage"] == "judge"][-1]
        store.close()
        for name in ("suite.json", "coverage.json"):
            shutil.copy(dest / name, HERE / name)
        report = await ReleaseGate().evaluate(suite=suite, services=services, repo_path=app, version="1", mold=mold, model_url=OPENROUTER_URL,
                                              model_key=os.environ["OPEN_ROUTER_API_KEY"], model_names=DEFAULT_LIVE_MODELS, samples=samples)
    rules = {key.casefold(): s.id for s in mold.statements if s.kind in REQUIRED_KINDS for key in (s.id, s.name) if key}
    own = Counter(next((rules[t.casefold()] for t in c.covers_rules if t.casefold() in rules), "-") for c in suite.checks)
    result = {"run": RUN.name, "first_build": FIRST_BUILD, "pages_added": [s.args for s in pages], "judge_most_usd": judged["most_usd"],
              "judge_usd": judged["cost_usd"], "judge_note": judged["note"], "checks": len(suite.checks), "most_of_one_rule": own.most_common(3),
              "passed": report.passed_count, "total": report.total, "reading_usd": report.usd,
              "red": {r.check_id: {"covers": r.covers_rules, "symptom": r.symptom, "details": r.details[:2]} for r in report.results if not r.passed}}
    (HERE / "rejudge.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))


logging.disable(logging.INFO)
read_env_file(ROOT / ".env")
asyncio.run(main())
