#!/usr/bin/env python3
"""Compare the builds in runs/ and write summary.json. Free: it only reads what the runs left behind."""

import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
NEON_OUTPUT_USD = 15 / 1e6


def row(folder: Path) -> dict:
    r = json.loads((folder / "result.json").read_text())
    said = [json.loads(line) for line in (folder / "said.jsonl").read_text().splitlines()]
    thinking = sum((m["usage"].get("reasoning") or 0) for m in said if m["role"] == "assistant" and "neon" in m["model"])
    return {"arm": r["arm"], "usd": r["usd"], "finished": r["last_stop"] == "stop", "seconds": r["seconds"],
            "hidden_checks": f"{r['hidden_checks']['passed']} of {r['hidden_checks']['of']}", "own_tests": r["hidden_checks"]["own_tests"]["pass"],
            "neon_thinking_tokens": thinking, "share_of_cost_spent_on_neon_thinking": round(thinking * NEON_OUTPUT_USD / r["usd"], 2)}


rows = {f.name: row(f) for f in sorted((HERE / "runs").iterdir()) if (f / "result.json").exists()}
average = {arm: round(mean(r["usd"] for r in rows.values() if r["arm"] == arm and r["finished"]), 4) for arm in ("routed-low", "neon-low")}
result = {"builds": rows, "average_usd_of_finished_builds": average, "routed_costs_less_by": round(1 - average["routed-low"] / average["neon-low"], 2)}
(HERE / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=1))
