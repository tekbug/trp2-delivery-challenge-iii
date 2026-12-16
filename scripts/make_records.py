"""Writes every record that is a fact from the files the harness kept: ledger/, deliveries/, RELEASES.md, RESULTS.md and CLAIMS.md.

    python scripts/make_records.py             from var/ (the database, the stage records and the apps' own databases)
    python scripts/make_records.py --check     writes nothing, and fails when a report does not follow from ledger/ and deliveries/

People write only records/: which runs count and what was done by hand (runs.json), and the claims in words (claims.md). A number in the
claims is written as {{name}} and filled in here. A link to a file that does not exist, or a name that has no value, stops the script.
"""

import argparse
import csv
import io
import json
import re
import sqlite3
import statistics
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DELIVERY = ("request_id", "kind", "version", "status", "received_utc", "answered_s", "finished_s", "attempts", "usd", "summary")
PAGES = ("RELEASES.md", "RESULTS.md", "CLAIMS.md")
HEAD = "<!-- Written by scripts/make_records.py. Change records/ or the harness, not this file. -->\n"


def export(root: Path, runs: list[dict[str, Any]]) -> None:
    db = _open(root / "var" / "harness.db")
    for run in runs:
        for product_id, in db.execute("select distinct product_id from orders where run_id = ?", (run["run_id"],)).fetchall():
            folder = root / "ledger" / product_id
            folder.mkdir(parents=True, exist_ok=True)
            stages = [_stage(dict(r)) for r in db.execute("select * from stages where run_id = ? and product_id = ? order by id", (run["run_id"], product_id))]
            _write_lines(folder / "stages.jsonl", stages + _gates_without_a_stage(db, root, run["run_id"], product_id, stages))
            _write_lines(folder / "routing.jsonl", routing_changes(root, product_id))
            _write_lines(folder / "releases.jsonl", [_release(db, root, dict(r)) for r in db.execute(
                "select * from releases where run_id = ? and product_id = ? order by released_at", (run["run_id"], product_id))])
            _write_lines(folder / "checks.jsonl", [_checks(v) for v in sorted((root / "var" / "checks" / product_id).glob("v*"), key=lambda v: int(v.name[1:]))])
            _write_deliveries(root, db, run["run_id"], product_id)


def _stage(r: dict[str, Any]) -> dict[str, Any]:
    ended = r["finished_at"] is not None
    return {"id": r["id"], "run_id": r["run_id"], "product": r["product_id"], "order": r["order_id"], "stage": r["stage"], "harness": r["harness"], "model": r["model"],
            "tokens_in": r["tokens_in"], "tokens_out": r["tokens_out"], "usd": r["cost_usd"] if ended else r["most_usd"],
            "usd_is": "an upper estimate" if not ended or "estimate" in (r["note"] or "") or "by hand" in (r["note"] or "") else "measured",
            "seconds": round(r["finished_at"] - r["started_at"], 1) if ended else None, "started_utc": _utc(r["started_at"]), "outcome": r["outcome"] or "not ended",
            "commit": r["commit_sha"] or "", "note": r["note"] or ""}


def _gates_without_a_stage(db: sqlite3.Connection, root: Path, run_id: str, product_id: str, stages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Until 16 December 2026 the gate was no stage, and nobody counted what the app paid to read the checks' messages. Its own records still show the last round."""
    found = []
    for version, order in db.execute("select version, order_id from releases where run_id = ? and product_id = ? order by released_at", (run_id, product_id)).fetchall():
        files = sorted((root / "var" / "checks" / product_id / f"v{version}" / "runs").glob("*.json"))
        readings = [d for f in files for s in json.loads(f.read_text()).get("steps", []) if "cost_usd" in (d := s.get("detail") or {})]
        if readings and not any(s["stage"] == "gate" and s["order"] == order for s in stages):
            found.append({"id": f"gate-{version}", "run_id": run_id, "product": product_id, "order": order, "stage": "gate", "harness": "direct", "model": ", ".join(sorted({d["model"] for d in readings})),
                          "tokens_in": sum(d["tokens_in"] for d in readings), "tokens_out": sum(d["tokens_out"] for d in readings), "usd": round(sum(d["cost_usd"] for d in readings), 6),
                          "usd_is": "a lower estimate", "seconds": None, "started_utc": "", "outcome": "passed", "commit": "",
                          "note": f"Added up from the records of the last round, {len(readings)} readings. What earlier rounds paid was not kept."})
    return found


def _release(db: sqlite3.Connection, root: Path, r: dict[str, Any]) -> dict[str, Any]:
    received = db.execute("select received_at from orders where run_id = ? and order_id = ?", (r["run_id"], r["order_id"])).fetchone()[0]
    repo = root / "var" / "repos" / r["product_id"]
    is_there = subprocess.run(["git", "-C", repo, "cat-file", "-e", r["commit_sha"]], capture_output=True).returncode == 0
    return {"product": r["product_id"], "version": r["version"], "commit": r["commit_sha"], "live_utc": _utc(r["switched_at"] or r["released_at"]), "run_id": r["run_id"],
            "order": r["order_id"], "seconds_from_order_to_live": round((r["switched_at"] or r["released_at"]) - received), "repo": r["repo_url"] if r["repo_url"].startswith("https") else "",
            "commit_is_in_the_repository": is_there, "notes": r["notes"]}


def _checks(folder: Path) -> dict[str, Any]:
    """What the hidden checks cover and what they caught. What they ask stays in their own repository."""
    gate, coverage = (json.loads((folder / f"{name}.json").read_text()) for name in ("gate_result", "coverage"))
    planted = json.loads((folder / "planted.json").read_text()) if (folder / "planted.json").exists() else {"bugs": []}
    return {"product": coverage["product_id"], "version": str(coverage["version"]), "written_by": coverage["examiner_model"], "checks": gate["total"], "passed": gate["passed_count"],
            "money_checks": sum(r["moves_money"] for r in gate["results"]), "runs_of_a_money_check": gate["money_repeats"], "safety_checks": sum(r["is_safety"] for r in gate["results"]),
            "rules": {rule: len(ids) for rule, ids in coverage["rule_coverage"].items()}, "rules_without_a_check": gate["uncovered_rules"],
            "planted": [{"kind": b["kind"], "line": b["line"], "was": b["was"], "now": b["now"], "caught_by": [*b["caught_by"]]} for b in planted["bugs"] if b["app_started"]]}


def routing_changes(root: Path, product_id: str) -> list[dict[str, Any]]:
    """Each change of model inside a stage, with what the calls cost until the change and after it."""
    found, rules = [], _reasons_of_the_router(root)
    for file in sorted((root / "conversations" / product_id).glob("*/calls.jsonl")):
        calls = [{"model": c["model"], "usd": c["usd"], "s": c.get("seconds") or 0, "about": c["purpose"],
                  "failed": "" if c["status"] == 200 and not c.get("problem") else c.get("problem") or f"the service answered {c['status']}"} for c in _lines(file)]
        found += _changes(calls, {"product": product_id, "order": file.parent.name, "stage": "discovery"})
    for file in sorted((root / "var" / "stages" / product_id).glob("*/router.jsonl")):
        calls = []
        for r in (r for r in _lines(file) if r.get("kind") == "decision" and r.get("actual")):
            why = (r.get("policy") or {}).get("fired") or ((r.get("engine") or {}).get("advice") or {}).get("why") or [r["reason"]]
            calls.append({"model": r["actual"]["model"].removeprefix("openrouter/"), "usd": r["actual"]["usd"], "s": r["actual"]["latency_s"],
                          "about": "; ".join(rules.get(w, w) for w in why), "failed": "the call failed" if r["actual"]["stop"] == "error" else ""})
        stage = json.loads((file.parent / "result.json").read_text())["stage"]
        found += _changes(calls, {"product": product_id, "order": re.sub(rf"^\d+-\d+-|-{stage}$", "", file.parent.name), "stage": stage})
    return found


def _reasons_of_the_router(root: Path) -> dict[str, str]:
    """The first sentence of what the policy says about each rule."""
    text = (root / "router" / "policy.yaml").read_text() if (root / "router" / "policy.yaml").exists() else ""
    rules = [(part.split("\n")[0].strip(), re.search(r"\bwhy: (?:>-)?(.+)", part, re.DOTALL)) for part in text.split("- id: ")[1:]]
    return {name: f"{re.split(r'(?<=[.]) ', ' '.join(why[1].split()))[0]} ({name})" for name, why in rules if why}


def _changes(calls: list[dict[str, Any]], where: dict[str, str]) -> list[dict[str, Any]]:
    starts = [i for i, c in enumerate(calls) if i == 0 or c["model"] != calls[i - 1]["model"]]
    spans = [calls[a:b] for a, b in zip(starts, [*starts[1:], len(calls)])]
    return [where | {"from": old[0]["model"], "to": new[0]["model"], "reason": old[-1]["failed"] or new[0]["about"], "before": _effect(old), "after": _effect(new)}
            for old, new in zip(spans, spans[1:])]


def _effect(calls: list[dict[str, Any]]) -> dict[str, Any]:
    return {"calls": len(calls), "answered": sum(not c["failed"] for c in calls), "usd": round(sum(c["usd"] for c in calls), 6), "seconds": round(sum(c["s"] for c in calls), 1)}


def _write_deliveries(root: Path, db: sqlite3.Connection, run_id: str, product_id: str) -> None:
    spent = {}
    if (own := root / "var" / "products" / product_id / "product.db").exists():
        spent = dict(_open(own).execute("select request_id, sum(json_extract(detail_json, '$.cost_usd')) from steps group by request_id").fetchall())
    folder = root / "deliveries"
    folder.mkdir(exist_ok=True)
    with (folder / f"{run_id}.csv").open("w", newline="") as out:
        write = csv.writer(out)
        write.writerow(DELIVERY)
        for r in db.execute("select * from deliveries where product_id = ? order by received_at", (product_id,)):
            first, last = json.loads(r["first_answer"] or "{}"), json.loads(r["final_outcome"] or "{}")
            seconds = [round(at - r["received_at"], 1) if at else "" for at in (r["answered_at"], r["finished_at"])]
            write.writerow([r["request_id"], r["kind"], (last or first).get("served_by_version", ""), last.get("status") or "not finished", _utc(r["received_at"]), *seconds, r["attempts"],
                            round(spent.get(r["request_id"]) or 0, 6), last.get("summary", "")])


def reports(root: Path, runs: list[dict[str, Any]]) -> dict[str, str]:
    """Every report as text, from ledger/, deliveries/ and records/ alone."""
    stages, routing, releases, checks = ([row for f in sorted((root / "ledger").glob(f"*/{name}.jsonl")) for row in _lines(f)] for name in ("stages", "routing", "releases", "checks"))
    served = {r["run_id"]: list(csv.DictReader((root / "deliveries" / f"{r['run_id']}.csv").open())) for r in runs}
    numbers = _numbers(root, runs, stages, releases, served)
    made = {s["commit"] for s in stages if s["commit"]}
    gaps = [f"Version {r['version']} of `{r['product']}` went live from `{r['commit'][:7]}`, and no stage in the ledger made that commit." for r in releases if r["commit"] not in made]
    gaps += [f"The commit `{r['commit'][:7]}` of version {r['version']} is not in its product's repository." for r in releases if not r["commit_is_in_the_repository"]]
    gaps += [f"Version {r['version']} of `{r['product']}` went live with rules that no hidden check covers: {left[1]}." for r in releases if (left := re.search(r"Nothing checks: (.+?)\.(?= |$)", r["notes"]))]
    gaps += [f"The hidden checks of version {c['version']} of `{c['product']}` missed {len(missed)} of {len(c['planted'])} bugs planted in its rules: " + "; ".join(f"`{b['was']}` made `{b['now']}`" for b in missed) + "."
             for c in checks if (missed := [b for b in c["planted"] if not b["caught_by"]])]
    gaps += [f"{len(rough)} of {len(stages)} stage costs are {which}s (stages {', '.join(str(s['id']) for s in rough)}).{more}"
             for which, more in (("upper estimate", ""), ("lower estimate", " The gate was not counted as a stage then, so what its earlier rounds paid is not known, and it was not held to the limit of $1."))
             if (rough := [s for s in stages if s["usd_is"].endswith(which)])]
    return {"RELEASES.md": _releases_page(releases, made), "RESULTS.md": _results_page(runs, stages, routing, releases, served, checks), "CLAIMS.md": _claims_page(root, runs, numbers, gaps)}


def _numbers(root: Path, runs, stages, releases, served) -> dict[str, str]:
    found = {"stages": str(len(stages)), "usd": f"${sum(s['usd'] for s in stages):.2f}", "releases": str(len(releases))}
    for run in runs:
        rows, name = served[run["run_id"]], run["name"]
        grade = json.loads((root / run["grade"]).read_text()) if run.get("grade") else {}
        found |= {f"{name}.score": str(grade.get("composite", "")), f"{name}.deliveries": str(len(rows)), f"{name}.finished": str(sum(r["status"] != "not finished" for r in rows)), f"{name}.deferred": str(sum(r["status"] == "deferred" for r in rows)),
                  f"{name}.usd": f"${sum(s['usd'] for s in stages if s['run_id'] == run['run_id']):.2f}", f"{name}.by_hand": str(len(run["by_hand"])),
                  f"{name}.rough_costs": str(sum(s["usd_is"] != "measured" for s in stages if s["run_id"] == run["run_id"]))}
        found |= {f"{name}.{axis}": f"{a['score']:g}" for axis, a in grade.get("axes", {}).items()}
        found |= {f"{name}.v{r['version']}.minutes": f"{r['seconds_from_order_to_live'] / 60:.0f}" for r in releases if r["run_id"] == run["run_id"]}
    return found


def _releases_page(releases: list[dict[str, Any]], made: set[str]) -> str:
    rows = [[f"`{r['product']}`", r["version"], f"`{r['commit']}`", r["live_utc"], f"`{r['run_id']}`", r["order"], "yes" if r["commit"] in made else "**no**", r["repo"] or "not on GitHub"] for r in releases]
    notes = "\n".join(f"- **`{r['product']}` {r['version']}:** {r['notes']}" for r in releases)
    return f"{HEAD}# Releases\n\n{_table(['Product', 'Version', 'Commit', 'Live since (UTC)', 'Sim Hours run', 'Order', 'A stage in the ledger made it', 'Repository'], rows)}\n\n## Notes\n\n{notes}\n"


def _results_page(runs, stages, routing, releases, served, checks) -> str:
    parts = [HEAD + "# Results\n\nEvery figure is worked out from [ledger/](ledger/) and [deliveries/](deliveries/)."]
    for run in runs:
        mine = [s for s in stages if s["run_id"] == run["run_id"]]
        rows = [[s["id"], s["order"], s["stage"], s["harness"], s["model"], s["outcome"], _usd(s["usd"], s), _minutes(s["seconds"])] for s in mine]
        rows.append(["", "**All**", "", "", "", "", f"**${sum(s['usd'] for s in mine):.4f}**", f"**{_minutes(sum(s['seconds'] or 0 for s in mine))}**"])
        parts.append(f"## {run['title']}\n\nRun `{run['run_id']}`.\n\n### Each stage\n\n{_table(['#', 'Order', 'Stage', 'Harness', 'Model', 'Outcome', 'Cost', 'Minutes'], rows)}\n\n~ is an upper estimate, ≥ a lower one.")
        rows = []
        for r in (r for r in releases if r["run_id"] == run["run_id"]):
            its = [s for s in mine if s["order"] == r["order"]]
            rows.append([r["order"], r["version"], f"${sum(s['usd'] for s in its):.4f}", _minutes(r["seconds_from_order_to_live"]), len(its)])
        parts.append(f"### Each accepted change\n\n{_table(['Order', 'Version', 'Cost', 'Minutes from order to live', 'Stages'], rows)}")
        parts.append(f"### Deliveries\n\n{_deliveries_table(served[run['run_id']])}\n\nEach one: [deliveries/{run['run_id']}.csv](deliveries/{run['run_id']}.csv).")
        products = {s["product"] for s in mine}
        if its := [c for c in checks if c["product"] in products]:
            parts.append("### Hidden checks\n\n" + _checks_tables(its))
        rows = [[c["order"], c["stage"], c["from"], c["to"], c["reason"], _shown(c["before"]), _shown(c["after"])] for c in routing if c["product"] in products]
        parts.append(f"### Routing changes inside a stage\n\n{_table(['Order', 'Stage', 'From', 'To', 'Why', 'Before', 'After'], rows)}")
    return "\n\n".join(parts) + "\n"


def _checks_tables(checks: list[dict[str, Any]]) -> str:
    rows = [[c["version"], f"{c['passed']} of {c['checks']}", f"{len(c['rules']) - len(c['rules_without_a_check'])} of {len(c['rules'])}", ", ".join(c["rules_without_a_check"]) or "none",
             f"{c['money_checks']}, {c['runs_of_a_money_check']} times each", f"{sum(bool(b['caught_by']) for b in c['planted'])} of {len(c['planted'])}" if c["planted"] else "not tried"] for c in checks]
    text = _table(["Version", "Passed at the last gate", "Rules with a check", "Rules without one", "Checks that move money", "Planted bugs caught"], rows)
    bugs = [[c["version"], f"`{b['was']}`", f"`{b['now']}`", b["kind"], ", ".join(b["caught_by"]) or "**nothing**"] for c in checks for b in c["planted"]]
    return text + (f"\n\nAfter the run, [harness/planted.py](harness/planted.py) put one bug at a time into a copy of the client's `rules.py`:\n\n{_table(['Version', 'Was', 'Planted', 'Kind', 'Caught by'], bugs)}" if bugs else "")


def _deliveries_table(rows: list[dict[str, str]]) -> str:
    by = {}
    for r in rows:
        by.setdefault((r["kind"], r["version"] or "none"), []).append(r)
    table = [[kind, version, len(mine), sum(r["status"] == "not finished" for r in mine), _middle(mine, "answered_s"), _middle(mine, "finished_s"), f"${sum(float(r['usd']) for r in mine):.4f}",
              f"${sum(float(r['usd']) for r in mine) / len(mine):.5f}"] for (kind, version), mine in sorted(by.items())]
    table.append(["**All**", "", len(rows), sum(r["status"] == "not finished" for r in rows), "", "", f"**${sum(float(r['usd']) for r in rows):.4f}**", ""])
    return _table(["Kind", "Version", "Deliveries", "Not finished", "Seconds to the answer (middle, slowest)", "Seconds to the end (middle, slowest)", "Cost", "Cost of each"], table)


def _claims_page(root: Path, runs: list[dict[str, Any]], numbers: dict[str, str], gaps: list[str]) -> str:
    text = (root / "records" / "claims.md").read_text()
    if unknown := [n for n in re.findall(r"\{\{(.+?)\}\}", text) if not numbers.get(n)]:
        sys.exit(f"records/claims.md names {', '.join(unknown)}, which has no value. Known: {', '.join(sorted(numbers))}")
    text = re.sub(r"\{\{(.+?)\}\}", lambda m: numbers[m[1]], text)
    if missing := [link for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", text) if not (root / link).exists() and link not in PAGES]:
        sys.exit(f"records/claims.md links to {', '.join(missing)}, which does not exist")
    by_hand = [f"- **{run['title']}:** {step}" for run in runs for step in run["by_hand"]]
    opened = re.search(r"^## Open\n\n(.*?)\n\n", (root / "planning" / "FAILURES.md").read_text(), re.MULTILINE | re.DOTALL)
    open_rows = [[c.strip() for c in row.split("|")[2:4]] for row in (opened[1].splitlines()[2:] if opened else [])]
    generated = {"gaps": "\n".join(f"- {g}" for g in gaps) or "- None.", "by hand": "\n".join(by_hand) or "- Nothing.", "open": _table(["What goes wrong", "What it costs"], open_rows)}
    for name, body in generated.items():
        marker = f"<!-- {name} -->"
        if marker not in text:
            sys.exit(f"records/claims.md must say where {marker} goes, because no gap may stay hidden")
        text = text.replace(marker, body)
    return HEAD + text


def _table(head: list[str], rows: list[list[Any]]) -> str:
    return "\n".join(["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |", *("| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |" for row in rows)])


def _middle(rows: list[dict[str, str]], key: str) -> str:
    seconds = [float(r[key]) for r in rows if r[key]]
    return f"{statistics.median(seconds):.1f}, {max(seconds):.1f}" if seconds else ""


def _usd(usd: float, stage: dict[str, Any]) -> str:
    return f"{ {'measured': '', 'a lower estimate': '≥ '}.get(stage['usd_is'], '~') }${usd:.4f}"


def _minutes(seconds: float | None) -> str:
    return "" if seconds is None else f"{seconds / 60:.1f}"


def _shown(effect: dict[str, Any]) -> str:
    return f"{effect['answered']} of {effect['calls']} calls answered, ${effect['usd']:.4f}, {effect['seconds']:.0f} s"


def _utc(at: float) -> str:
    return datetime.fromtimestamp(at, UTC).strftime("%Y-%m-%d %H:%M:%S")


def _open(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def _lines(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")] if path.exists() else []


def _write_lines(path: Path, rows: list[dict[str, Any]]) -> None:
    out = io.StringIO()
    for row in rows:
        out.write(json.dumps(row, ensure_ascii=False) + "\n")
    path.write_text(out.getvalue())


def main(root: Path, *, check: bool) -> int:
    runs = json.loads((root / "records" / "runs.json").read_text())
    if not check:
        export(root, runs)
    pages = reports(root, runs)
    stale = [name for name, text in pages.items() if not (root / name).exists() or (root / name).read_text() != text]
    if check:
        print(f"out of date: {', '.join(stale)}. Run scripts/make_records.py" if stale else "every report follows from the ledger")
        return bool(stale)
    for name, text in pages.items():
        (root / name).write_text(text)
    print(f"written: {', '.join(pages)}; changed: {', '.join(stale) or 'none'}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    sys.exit(main(ROOT, check=parser.parse_args().check))
