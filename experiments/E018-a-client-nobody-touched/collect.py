"""Writes summary.json: what the two rehearsals cost and what their checks caught, from var/mock/<run>.

    python experiments/E018-a-client-nobody-touched/collect.py [folder of a gate that ran again]
"""

import collections
import json
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RUNS = {"first, on the Mac": "20261216-160546-northsound", "second, in the sandbox's image": "20261216-165523-northsound"}


def readings(folder: Path) -> dict[str, dict[str, float]]:
    found = collections.defaultdict(lambda: {"readings": 0, "usd": 0.0})
    for file in folder.glob("*.json"):
        for d in (s.get("detail") or {} for s in json.loads(file.read_text())["steps"]):
            if "cost_usd" in d:
                found[d["model"]]["readings"] += 1
                found[d["model"]]["usd"] = round(found[d["model"]]["usd"] + d["cost_usd"], 6)
    return dict(found)


def seconds(folder: Path) -> int:
    times = [s["at"] for file in folder.glob("*.json") for s in json.loads(file.read_text())["steps"]]
    return round(max(times) - min(times))


def about(name: str) -> dict:
    work = ROOT / "var" / "mock" / name
    stages = sqlite3.connect(work / "harness.db").execute("select order_id, stage, round(cost_usd, 6), round(finished_at - started_at, 1), note from stages order by id").fetchall()
    own = next((work / "products").glob("*/product.db"))
    live = sqlite3.connect(own).execute("select sum(json_extract(detail_json, '$.cost_usd')) from steps").fetchone()[0]
    versions = {}
    for folder in sorted(work.glob("checks/*/v*")):
        gate, planted = (json.loads((folder / f"{f}.json").read_text()) for f in ("gate_result", "planted"))
        versions[folder.name] = {"checks": gate["total"], "passed": gate["passed_count"], "rules_without_a_check": gate["uncovered_rules"], "gate": readings(folder / "runs"), "gate_seconds": seconds(folder / "runs"),
                                 "planted": planted["planted"], "caught": planted["caught"],
                                 "missed": [f"{b['was']} -> {b['now']}" for b in planted["bugs"] if not b["caught_by"]]}
    gates = sum(m["usd"] for v in versions.values() for m in v["gate"].values())
    return {"trace": f"traces/mock/{name}", "stages": [dict(zip(("order", "stage", "usd", "seconds", "note"), s)) for s in stages], "versions": versions,
            "usd": {"stages": round(sum(s[2] for s in stages), 4), "gates": round(gates, 4), "live": round(live, 4), "all": round(sum(s[2] for s in stages) + gates + live, 4)}}


summary = {title: about(name) for title, name in RUNS.items()}
if len(sys.argv) > 1:
    again = Path(sys.argv[1])
    summary["version 2 of the second, its gate again with a patient reader"] = {"passed": json.loads((again / "gate_result.json").read_text())["passed_count"], "gate": readings(again / "runs"), "gate_seconds": seconds(again / "runs")}
(HERE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
