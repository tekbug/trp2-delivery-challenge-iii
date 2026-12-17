"""What the real Sim Hours did, so that the mock does the same.

    python -m twin.real <debrief> <steps-v1.jsonl> [<steps-v2.jsonl> ...]     adds a run to twin/real.json

The debrief is what the `run_debrief` tool gives after a run. The steps are written by the app that ran it. Only names of fields, kinds of
refusals and times are kept: no client's words, and nothing of how the run was graded.
"""

import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

LONG_LIST = re.compile(r"\[[\d\s.,]+\]")
KEPT = Path(__file__).with_name("real.json")
ENDS = {"action.started": ("action.done", "action.failed"), "world.read": ("world.read", "reader.extracted", "reader.reused", "action.started")}


def fields(value: Any, path: str = "") -> dict[str, str]:
    """Every field with its type. The key of a record that repeats its own id is shown as *."""
    if isinstance(value, dict):
        found = {}
        for key, inner in value.items():
            is_own_id = isinstance(inner, dict) and any(inner.get(k) == key for k in inner if k.endswith("id"))
            found |= fields(inner, f"{path}.{'*' if is_own_id else key}".lstrip("."))
        return found or {path: "dict"}
    if isinstance(value, list):
        return {k: v for inner in value for k, v in fields(inner, f"{path}[]").items()} or {path: "list"}
    return {path: type(value).__name__}


def add(known: dict[str, str], seen: dict[str, str]) -> dict[str, str]:
    """An empty list says nothing once a full one was seen."""
    both = known | seen
    return dict(sorted((k, v) for k, v in both.items() if not (v == "list" and any(o.startswith(f"{k}[]") for o in both))))


def learn(debrief: dict[str, Any], deliveries: list[dict[str, Any]], steps: list[list[dict[str, Any]]]) -> dict[str, Any]:
    services: dict[str, dict[str, Any]] = {}
    for step in debrief["steps"]:
        call = step["tool"]
        if step["type"] != "service.called" or not isinstance(call, dict):
            continue
        service = services.setdefault(call["tool"], {"answer": {}, "refusals": {}})
        if call["status"] == "ok":
            service["answer"] = add(service["answer"], fields(call["result"]))
        else:
            service["refusals"][call["result"]["error"]] = sorted(call["result"])
    return {"seconds": {debrief["run_id"]: sorted(round(s, 1) for one in steps for s in _seconds(one))}, "services": services,
            "events": {d["kind"]: sorted(d["payload"]) for d in deliveries}}


def together(known: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    """Nothing that one run showed is lost when another is learned. Learning the same run again changes nothing."""
    services, nothing = {}, {"answer": {}, "refusals": {}}
    for name in sorted(known.get("services", {}).keys() | new["services"].keys()):
        before, now = known.get("services", {}).get(name, nothing), new["services"].get(name, nothing)
        services[name] = {"answer": add(before["answer"], now["answer"]), "refusals": dict(sorted((before["refusals"] | now["refusals"]).items()))}
    runs = known.get("seconds", {}) | new["seconds"]
    every = sorted(s for seconds in runs.values() for s in seconds)
    return {"services": services, "events": dict(sorted((known.get("events", {}) | new["events"]).items())), "calls_timed": len(every),
            "seconds_by_tenth": [every[int(len(every) * n / 10)] for n in range(10)] + [every[-1]], "seconds": runs}


def _seconds(steps: list[dict[str, Any]]) -> list[float]:
    """From a step that calls a service to the next step of the same delivery."""
    open_calls: dict[str, dict[str, Any]] = {}
    found = []
    for step in steps:
        before = open_calls.pop(step["request_id"], None)
        if before and step["step"] in ENDS[before["step"]]:
            found.append(step["at"] - before["at"])
        if step["step"] in ENDS:
            open_calls[step["request_id"]] = step
    return found


def read_debrief(path: Path) -> dict[str, Any]:
    text = path.read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def main(debrief: Path, *steps: Path) -> None:
    rows = [[json.loads(line) for line in path.read_text().splitlines()] for path in steps]
    with sqlite3.connect(f"file:{steps[0].parent / 'product.db'}?mode=ro", uri=True) as db:
        deliveries = [{"kind": k, "payload": json.loads(p)} for k, p in db.execute("select distinct kind, payload from deliveries")]
    known = json.loads(KEPT.read_text()) if KEPT.exists() else {}
    text = json.dumps(together(known, learn(read_debrief(debrief), deliveries, rows)), indent=1)
    KEPT.write_text(LONG_LIST.sub(lambda m: " ".join(m[0].split()), text) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
