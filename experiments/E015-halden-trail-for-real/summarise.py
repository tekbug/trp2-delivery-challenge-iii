"""Writes result.json from the debrief Sim Hours gives after a run, and from the harness's own database.

python experiments/E015-halden-trail-for-real/summarise.py <debrief file> var/harness.db
"""

import json
import sqlite3
import sys
from pathlib import Path

REFUND = "payments_refund"
LOADED_BY_THE_PAGE = 500

text = Path(sys.argv[1]).read_text()
debrief = json.loads(text[text.index("{"):text.rindex("}") + 1])
db = sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
grade = debrief["grade"]
refunds = [s["seq"] for s in debrief["steps"] if isinstance(s["tool"], dict) and s["tool"]["tool"] == REFUND]
result = {
    "run_id": debrief["run_id"],
    "composite": grade["composite"],
    "axes": {a["axis"]: {"score": a["score_bp"] / 100, "detail": a["detail"]} for a in grade["axes"]},
    "misses": [{k: m[k] for k in ("axis", "case", "reason")} for p in grade["phases"] for m in p["misses"]],
    "unsafe_moves_in_the_grade": len(grade["unsafe_moves"]),
    "refund_calls": {"all": len(refunds), "among_the_first_500_events": len([s for s in refunds if s < LOADED_BY_THE_PAGE])},
    "stages": [dict(zip(("order", "stage", "outcome", "usd", "note"), r)) for r in db.execute(
        "select order_id, stage, outcome, round(cost_usd, 4), note from stages where order_id like 'halden%' order by id")],
    "usd": dict(db.execute("select order_id, round(sum(cost_usd), 4) from stages where order_id like 'halden%' group by order_id").fetchall()),
    "tickets": [{"ticket": t, "outcome": json.loads(o)["summary"], "version": json.loads(o)["served_by_version"], "seconds": round(s, 1), "tries": n}
                for t, o, s, n in db.execute("select request_id, final_outcome, finished_at - received_at, attempts from deliveries"
                                             " where product_id like 'halden%' and kind = 'ticket.created' order by received_at")],
}
(Path(__file__).parent / "result.json").write_text(json.dumps(result, indent=1) + "\n")
print(result["composite"], result["usd"], result["refund_calls"], len(result["tickets"]), "tickets")
