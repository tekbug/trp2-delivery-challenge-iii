"""Why some of the new checks are red on E019's first version as it was released. Writes red.json. About a cent."""

import asyncio
import json
import logging
import os
import tempfile
from pathlib import Path

from run import HALDEN, HERE, ROOT, of_halden

from harness.__main__ import OPENROUTER_URL, read_env_file
from harness.gate import ReleaseGate
from harness.judge import CheckSuite
from harness.pipeline import DEFAULT_LIVE_MODELS
from harness.products import export_version


async def main() -> None:
    mold, services, samples, commit = of_halden()
    bugs, found = json.loads((HERE / "bugs.json").read_text()), {}
    with tempfile.TemporaryDirectory() as tmp:
        app = export_version(ROOT / "var" / "repos" / HALDEN, commit, Path(tmp) / "app")
        for name, folder in (("low, enough money", "checks-low"), ("high", "checks-high")):
            suite = CheckSuite.model_validate_json((HERE / folder / HALDEN / "v1" / "suite.json").read_text())
            suite.checks = [c for c in suite.checks if c.id in bugs[name]["failed_without_a_bug"]]
            report = await ReleaseGate().evaluate(suite=suite, services=services, repo_path=app, version="1", mold=mold, model_url=OPENROUTER_URL, model_key=os.environ["OPEN_ROUTER_API_KEY"],
                                                  model_names=DEFAULT_LIVE_MODELS, samples=samples)
            found[name] = [{"check": r.check_id, "title": r.title, "rules": r.covers_rules, "details": r.details, "calls": [{k: v for k, v in c.items() if k in ("tool", "args", "error")} for c in r.calls],
                            "wants": [a.model_dump(exclude_defaults=True) for c in suite.checks if c.id == r.check_id for a in c.assertions],
                            "message": [w.response.get("text") for c in suite.checks if c.id == r.check_id for w in c.world_responses if w.tool == "helpdesk_get_ticket"]} for r in report.results]
    (HERE / "red.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n")


logging.disable(logging.INFO)
read_env_file(ROOT / ".env")
asyncio.run(main())
