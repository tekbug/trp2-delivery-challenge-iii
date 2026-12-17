"""Tests the user's proposal against PASS-MARKS.md. `python experiments/E022-who-writes-the-rules/run.py write|write-high|check|ask`"""

import asyncio
import json
import logging
import os
import re
import secrets
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

import httpx2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from harness.__main__ import OPENROUTER_URL, read_env_file  # noqa: E402
from harness.contract import World as WorldAccess  # noqa: E402
from harness.discovery import WRITER, Discovery  # noqa: E402
from harness.models import MeteredModel, Offer, Purse, Upstream  # noqa: E402
from harness.mold import Answered, Conversation, Draft, Mold, grounded, unknown_refs, unused  # noqa: E402
from harness.orders import OrderRun  # noqa: E402
from harness.serve import serving  # noqa: E402
from harness.store import Caps, Store  # noqa: E402
from twin.desk import Seed  # noqa: E402
from twin.ferry import FERRY_DAY_ONE  # noqa: E402
from twin.score import facts_found  # noqa: E402
from twin.server import World  # noqa: E402

SPARK = Offer("meta/muse-spark-1.3")
CHECKER = "google/gemini-decision-2"
SETS = {"halden": ("var/harness.db", "halden-trail-b82a63b2", "M19"), "ferry": ("var/mock/20261217-223823-northsound-day-one/harness.db", None, "M17")}
FLAG_AT = 0.5
ASKED = ("Rule {id} is: “{text}”\nWould a builder who has only these rules and services have to guess what the app does in a case that rule {id} names?")
MEANS = {"true": "Something that the app has to do or to count in a case that this rule names is not said anywhere, or it can be read in two ways that lead to different actions.",
         "false": "For every case that this rule names, the rules say what the app does."}


def prices(folder: Path) -> Path:
    known = json.loads((ROOT / "router" / "prices.json").read_text())
    known["models"][f"openrouter/{SPARK.model}"] = {"usd": {"input": 1.25, "output": 4.25, "cacheRead": 0.15, "cacheWrite": 1.25}}
    (folder / "prices.json").write_text(json.dumps(known))
    return folder / "prices.json"


def kept(name: str) -> tuple[Mold, Conversation]:
    path, product, _ = SETS[name]
    db = sqlite3.connect(f"file:{ROOT / path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    order = db.execute("select * from orders where kind = 'new_product' and (? is null or product_id = ?)", (product, product)).fetchone()
    key = (order["run_id"], order["order_id"])
    mold = Mold.model_validate_json(db.execute("select mold from molds where run_id = ? and order_id = ?", key).fetchone()[0])
    answers = [Answered(r["number"], r["persona_id"], r["question"], r["why"], r["answer"], bool(r["refused"]), r["subject"])
               for r in db.execute("select * from questions where run_id = ? and order_id = ? order by number", key)]
    before_the_draft = [a for a in answers if not a.why.startswith(("our default", "nobody said it"))]
    return mold, Conversation(order["client_name"], order["request_text"], {a.persona_id: a.persona_id for a in answers if not a.is_page}, before_the_draft)


async def write(effort: str = "low") -> dict:
    found = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name in SETS:
            neon, talk = kept(name)
            purse = Purse(0.15)
            spark = MeteredModel(Upstream(OPENROUTER_URL, os.environ["OPEN_ROUTER_API_KEY"]), SPARK, prices(Path(tmp)), purse, effort=effort)
            setting = "\n".join([f"The client: {talk.client_name}", "", "Their people:", *(f"- {p}" for p in talk.people), "", "The services the app may use:", *(f"- {s.name}: {s.what}" for s in neon.services)])
            started = time.monotonic()
            draft = await spark.ask([{"role": "system", "content": WRITER}, {"role": "user", "content": f"{setting}\n\n{talk.script()}\n\nWrite the mold."}], Draft, purpose="the mold", least_tokens=4000)
            said = talk.said()
            rules = [grounded(s, f"M{i}", said) for i, s in enumerate(draft.statements, 1)]
            names = {s.name for s in neon.statements if re.fullmatch(r"[RC]\d+", s.name)}
            about = re.compile(r"merged" if name == "halden" else r"weekly|harbour", re.IGNORECASE)
            found[name] = {"usd": purse.spent_usd, "seconds": round(time.monotonic() - started), "calls": purse.calls, "rules": len(rules), "neon_rules": len(neon.statements),
                           "numbered_rules_missing": sorted(n for n in names if not any(re.search(rf"\b{n}\b", f"{s.name} {s.text}") for s in rules)),
                           "sentences_left_out": [w.words for w in unused(said, rules)], "numbers_nobody_said": {s.id: s.numbers_nobody_said for s in rules if s.numbers_nobody_said},
                           "points_at_nothing": [r for s in draft.statements for r in unknown_refs(s, said)], "defaults": [{"text": s.text, "why": s.why, "asks": s.confirm_question} for s in rules if s.is_default],
                           "about_the_bad_rule": [{"text": s.text, "default": s.is_default, "asks": s.confirm_question, "why": s.why} for s in rules if about.search(s.text)]
                           + [c.model_dump() for c in draft.cases if about.search(c.model_dump_json())], "draft": draft.model_dump()}
    return found


async def check() -> dict:
    found = {}
    async with httpx2.AsyncClient(timeout=120) as http:
        for name, (_, _, bad) in SETS.items():
            mold, _ = kept(name)
            state = {"rules": {s.id: f"{s.name + ': ' if s.name else ''}{s.text}" for s in mold.statements}, "services": {s.name: s.what for s in mold.services}}
            questions = {s.id: {"type": "noul", "instructions": ASKED.format(id=s.id, text=s.text), "criteria": MEANS} for s in mold.statements}
            started = time.monotonic()
            reply = await http.post(f"{OPENROUTER_URL}/decisions", json={"model": CHECKER, "state": state, "questions": questions}, headers={"Authorization": f"Bearer {os.environ['OPEN_ROUTER_API_KEY']}"})
            body = reply.json()
            if reply.status_code != 200:
                found[name] = {"status": reply.status_code, "said": body}
                continue
            scores = {i: a.get("noul") for i, a in body["answers"].items()}
            flagged = [i for i, p in scores.items() if p is not None and p >= FLAG_AT]
            found[name] = {"seconds": round(time.monotonic() - started, 1), "usage": body.get("usage"), "bad_rule": bad, "its_score": scores[bad], "its_place": sorted(scores, key=lambda i: -(scores[i] or 0)).index(bad) + 1,
                           "flagged": flagged, "good_ones_flagged": [i for i in flagged if i != bad], "scores": scores}
    return found


async def ask() -> dict:
    scenario, (factory, app) = FERRY_DAY_ONE, (secrets.token_urlsafe(24), secrets.token_urlsafe(24))
    world = World(scenario, scenario.desk(Seed([], [], {})), scenario.desk(scenario.practice), factory, app)
    world.order_id = "build"
    with tempfile.TemporaryDirectory() as tmp:
        store = Store(Path(tmp) / "harness.db", HERE / "trace")
        async with serving(world.app) as url:
            store.add_order(run_id="spark", order_id="build", kind="new_product", product_id=scenario.name, client_name=scenario.client_name, request_text=scenario.request_text,
                            virtual_now=scenario.starts_at.isoformat(), model_gateway=None, world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=factory, app_token=app))
            stage = Discovery(upstream=Upstream(OPENROUTER_URL, os.environ["OPEN_ROUTER_API_KEY"]), prices=prices(Path(tmp)), keep=HERE / "conversation", stop_file=ROOT / "var" / "STOP",
                              askers=(SPARK,), writers=(SPARK,))
            started, problem, mold = time.monotonic(), "", None
            try:
                mold = await stage.run(OrderRun(store.order("spark", "build"), store, Caps()))
            except Exception as e:
                problem = f"{type(e).__name__}: {e}"
        row = store.stages("spark")[-1]
        answers = store.answers(store.order("spark", "build"))
        store.close()
    heard, nothing_new = set(), 0
    for a in answers:
        new = {s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[^a-z])|\n+", a.answer) if re.search(r"\w", s)} - heard
        heard |= new
        nothing_new += not a.is_page and not new
    facts = facts_found(scenario, world.asked, [w.words for s in mold.statements for w in s.said] if mold else [])
    return {"problem": problem, "seconds": round(time.monotonic() - started), "usd": row["cost_usd"], "note": row["note"], "questions": sum(not a.is_page for a in answers), "brought_nothing_new": nothing_new,
            **facts, "rules_by_name": sorted({s.name for s in mold.statements if s.name}) if mold else [], "the_weekly_job": [s.text for s in mold.statements if re.search("harbour|weekly", s.text)] if mold else [],
            "defaults": [s.text for s in mold.statements if s.is_default] if mold else []}


if __name__ == "__main__":
    logging.disable(logging.INFO)
    read_env_file(ROOT / ".env")
    which = sys.argv[1]
    result = asyncio.run({"write": write, "write-high": lambda: write("high"), "check": check, "ask": ask}[which]())
    (HERE / f"{which}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(f"written: {which}.json")
