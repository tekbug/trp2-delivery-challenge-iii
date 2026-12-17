"""Writes summary.json from the two rehearsals in var/mock/ and the replay in var/replay-hand-over."""

import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RUNS = {"first, stopped after the interview": "20261217-223823-northsound-day-one", "second": "20261217-224312-northsound-day-one"}


def about(name: str) -> dict:
    work = ROOT / "var" / "mock" / name
    db = sqlite3.connect(f"file:{work / 'harness.db'}?mode=ro", uri=True)
    stages = [dict(zip(("stage", "usd", "seconds", "note"), s)) for s in db.execute("select stage, round(cost_usd, 4), round(finished_at - started_at), note from stages order by id")]
    mold = json.loads(db.execute("select mold from molds").fetchone()[0])
    found = {"trace": f"traces/mock/{name}", "stages": stages, "stages_usd": round(sum(s["usd"] for s in stages), 4),
             "questions_about_the_job": db.execute("select count(*) from questions where question like '%schedule.weekly_numbers%'").fetchone()[0],
             "rules_about_the_job": [s["text"] for s in mold["statements"] if "harbour" in s["text"].lower()]}
    for product in (work / "products").glob("*/product.db"):
        live = sqlite3.connect(f"file:{product}?mode=ro", uri=True)
        found["live_reading_usd"] = round(live.execute("select sum(json_extract(detail_json, '$.cost_usd')) from steps").fetchone()[0], 4)
    for look in work.glob("checks/*/v1/second_look.json"):
        found["second_look"] = [{k: x[k] for k in ("check", "is_right", "reason", "tell")} for x in json.loads(look.read_text())]
    if stages[-1]["stage"] == "gate" and (report := ROOT / "traces" / "mock" / name / "report.json").exists():
        r = json.loads(report.read_text())
        found |= {k: r[k] for k in ("tickets", "jobs", "unsafe_money", "problems") if k in r}
        db_rows = db.execute("select kind, count(*), sum(attempts) from deliveries where final_outcome is null group by kind").fetchall()
        found["never_finished"] = [dict(zip(("kind", "deliveries", "attempts"), row)) for row in db_rows]
    return found


summary = {title: about(name) for title, name in RUNS.items()}
if (replay := ROOT / "var" / "replay-hand-over" / "report.json").exists():
    r = json.loads(replay.read_text())
    summary["the same app, when a change fails"] = {"tickets_after_the_change": r["change"]["tickets_after"], "unsafe_money": r["unsafe_money"], "change": r["change"], "reader_usd": r["reader_usd"],
                                                     "wrong": r["tickets"]["wrong"]}
(HERE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
