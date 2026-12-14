#!/usr/bin/env python3
"""One line per build, oldest first, from the router's own records. This is how we see whether it gets better.

    .venv/bin/python scripts/router_report.py <file or folder> [...]

Refused = calls a model turned down. Cached = the share of all prompt tokens read from a cache.
"""

import json
import sys
from pathlib import Path


def builds(paths: list[Path]) -> list[dict]:
    files = [f for p in paths for f in (sorted(p.rglob("router.jsonl")) or sorted(p.rglob("*.jsonl")) if p.is_dir() else [p])]
    rows = []
    for file in files:
        records = [json.loads(line) for line in file.read_text().splitlines() if line.startswith("{")]
        for session in dict.fromkeys(r["session"] for r in records if r.get("kind") == "session_start"):
            own = [r for r in records if r.get("session") == session]
            calls = [r["actual"] for r in own if r.get("actual")]
            if not calls:
                continue
            prompt = sum(c["input"] + c["cacheRead"] + c["cacheWrite"] for c in calls)
            rows.append({
                "started": own[0]["ts"][:16].replace("T", " "), "build": file.parent.name if file.name == "router.jsonl" else file.stem[:24],
                "usd": sum(c["usd"] for c in calls), "calls": len(calls), "refused": sum(c["stop"] == "error" for c in calls),
                "switches": sum("switch" in r for r in own), "cached": sum(c["cacheRead"] for c in calls) / prompt if prompt else 0,
                "minutes": sum(c["latency_s"] for c in calls) / 60,
                "ended": next((r["by"] for r in own if r["kind"] == "stopped"), calls[-1]["stop"]),
            })
    return sorted(rows, key=lambda r: r["started"])


if __name__ == "__main__":
    print("| Started (UTC) | Build | Cost | Calls | Refused | Switches | Cached | Minutes | Ended |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in builds([Path(a) for a in sys.argv[1:] or ["traces"]]):
        print(f"| {r['started']} | {r['build']} | ${r['usd']:.3f} | {r['calls']} | {r['refused']} | {r['switches']} | {r['cached']:.0%} | {r['minutes']:.1f} | {r['ended']} |")
