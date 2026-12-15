"""Run the gate again on a kept run: regate.py <run folder> <output folder> [<samples.json from a practice round>]"""
import asyncio, json, os, sys
from pathlib import Path

from harness.__main__ import read_env_file
from harness.gate import ReleaseGate
from harness.judge import CheckSuite
from harness.mold import Mold
from harness.pipeline import DEFAULT_LIVE_MODELS
from harness.practice import Sample

run, out = Path(sys.argv[1]), Path(sys.argv[2])
read_env_file(Path(".env"))
repo, = (run / "repos").iterdir()
checks, = (run / "checks").glob("*/v1")
samples = [Sample(**s) for s in json.loads(Path(sys.argv[3]).read_text())] if len(sys.argv) > 3 else None
suite = CheckSuite.model_validate_json((checks / "suite.json").read_text())
report = asyncio.run(ReleaseGate().evaluate(suite=suite, services=json.loads((repo / "services.json").read_text()), repo_path=repo, version="1",
    mold=Mold.model_validate_json((repo / "mold.json").read_text()), model_url="https://openrouter.ai/api/v1", model_key=os.environ["OPEN_ROUTER_API_KEY"],
    model_names=DEFAULT_LIVE_MODELS, keep_dir=out, samples=samples))
print(report.passed_count, "of", report.total, report.environment_error)
for r in report.results:
    if not r.passed: print(r.check_id, r.passed_runs, "/", r.runs, r.details)
