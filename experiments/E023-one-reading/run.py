"""Tests for PASS-MARKS.md. `python experiments/E023-one-reading/run.py compare|neon-high|opus-high|bugs`"""

import asyncio
import json
import logging
import os
import re
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from harness.__main__ import ANTHROPIC_URL, OPENROUTER_URL, read_env_file  # noqa: E402
from harness.discovery import WRITER  # noqa: E402
from harness.gate import ReleaseGate  # noqa: E402
from harness.judge import CheckSuite, Examiner  # noqa: E402
from harness.models import NEON_NOT_URGENT, MeteredAnthropic, MeteredModel, Purse, Upstream  # noqa: E402
from harness.mold import Answered, Conversation, Draft, Mold, grounded, unused  # noqa: E402
from harness.orders import OrderRun  # noqa: E402
from harness.pipeline import DEFAULT_BUILD_MODELS, DEFAULT_LIVE_MODELS  # noqa: E402
from harness.planted import plant  # noqa: E402
from harness.practice import Sample  # noqa: E402
from harness.store import Caps, Store  # noqa: E402

HALDEN = "halden-trail-b82a63b2"
SPARK = ROOT / "experiments" / "E022-who-writes-the-rules" / "conversation" / "northsound-day-one" / "build"
SETS = {"A": ("var/harness.db", HALDEN, ("M19",)), "B": ("var/mock/20261217-223823-northsound-day-one/harness.db", None, ("M17",)),
        "C": (None, None, ("M1", "M8", "M12")), "D": ("var/mock/20261217-224312-northsound-day-one/harness.db", None, ())}

COMPARE = """A builder will make an app from a set of rules and sees nothing else. An examiner will test that app and also reads the conversation that the rules were written from. Both have to mean the same, or a good app fails. \
You compare the rules with the conversation before anything is built.

Go through the rules one by one, and then through the conversation. Name a rule only when there is a case, one that will really come up, in which an app built from the rules would act differently from an app built from what the people said. Say in `case` what that case is and what each of the two apps would do. Kinds:
- `contradicts`: the rule says something else than they did.
- `adds`: the rule gives as the client's word something that nobody said, and it changes what the app does. A rule that is marked as a default is not such a case.
- `leaves_out`: they said something that the app has to do, or it has to do something that a rule only mentions, and no rule says what.
- `two_ways`: the rule can be read in two ways that lead to different actions, and nothing in the conversation or the other rules settles it. Defaults count here too.

Wording, style, order and repetition are no differences. Neither is something a careful builder would do the same way in any case. Where the rules are fine, send nothing.

`rests_on` holds the numbers of the sentences that show it, such as 7.2, or nothing when nobody spoke of it. `settled` is the whole rule as it should read. Where the conversation does not settle it, choose what does least harm when it is wrong, and put the question for the client in `ask`; otherwise `ask` is ""."""


class Difference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule: str
    case: str
    kind: Literal["contradicts", "adds", "leaves_out", "two_ways"]
    rests_on: list[str]
    settled: str
    ask: str


class Differences(BaseModel):
    model_config = ConfigDict(extra="forbid")

    differences: list[Difference]


def kept(which: str) -> tuple[Mold, Conversation]:
    path, product, _ = SETS[which]
    if path is None:
        body = json.loads((SPARK / "mold.json").read_text())
        rows = [json.loads(line) for line in (SPARK / "conversation.jsonl").read_text().splitlines()]
        answers = [Answered(**{k: r[k] for k in ("number", "persona_id", "question", "why", "answer", "refused", "subject") if k in r}) for r in rows if "persona_id" in r]
        _, talk = kept("B")
        return Mold.model_validate(body), Conversation(talk.client_name, talk.request, {}, answers)
    db = sqlite3.connect(f"file:{ROOT / path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    order = db.execute("select * from orders where kind = 'new_product' and (? is null or product_id = ?)", (product, product)).fetchone()
    key = (order["run_id"], order["order_id"])
    mold = Mold.model_validate_json(db.execute("select mold from molds where run_id = ? and order_id = ?", key).fetchone()[0])
    answers = [Answered(r["number"], r["persona_id"], r["question"], r["why"], r["answer"], bool(r["refused"]), r["subject"])
               for r in db.execute("select * from questions where run_id = ? and order_id = ? order by number", key)]
    return mold, Conversation(order["client_name"], order["request_text"], {}, answers)


async def compare() -> dict:
    found = {}
    for which, (_, _, known) in SETS.items():
        mold, talk = kept(which)
        purse = Purse(0.30)
        opus = MeteredAnthropic(Upstream(ANTHROPIC_URL, os.environ["ANTHROPIC_API_KEY"]), purse, effort="low")
        started = time.monotonic()
        sent = await opus.ask(COMPARE, f"## The conversation\n\n{talk.script()}\n\n## The rules\n\n{mold.as_markdown(quotes=False)}", Differences, purpose="compare the rules", least_tokens=1500, most_tokens=8000)
        named = [d.rule for d in sent.differences]
        found[which] = {"usd": purse.spent_usd, "seconds": round(time.monotonic() - started), "rules": len(mold.statements), "known": known, "known_and_named": [k for k in known if k in named],
                        "others_named": sorted({*named} - {*known}), "differences": [d.model_dump() for d in sent.differences]}
    return found


async def neon_high() -> dict:
    mold, talk = kept("A")
    talk.answered = [a for a in talk.answered if not a.why.startswith(("our default", "nobody said it"))]
    purse = Purse(0.40)
    neon = MeteredModel(Upstream(OPENROUTER_URL, os.environ["OPEN_ROUTER_API_KEY"]), NEON_NOT_URGENT, ROOT / "router" / "prices.json", purse, effort="high", seconds=600, tries=1)
    setting = "\n".join([f"The client: {talk.client_name}", "", "Their people:", *(f"- {p}" for p in {a.persona_id: 0 for a in talk.answered if not a.is_page}), "", "The services the app may use:", *(f"- {s.name}: {s.what}" for s in mold.services)])
    started = time.monotonic()
    draft = await neon.ask([{"role": "system", "content": WRITER}, {"role": "user", "content": f"{setting}\n\n{talk.script()}\n\nWrite the mold."}], Draft, purpose="the mold", least_tokens=4000, most_tokens=48_000)
    said = talk.said()
    rules = [grounded(s, f"M{i}", said) for i, s in enumerate(draft.statements, 1)]
    return {"usd": purse.spent_usd, "seconds": round(time.monotonic() - started), "calls": purse.calls, "rules": len(rules), "cases": len(draft.cases),
            "numbered_rules_missing": [f"R{n}" for n in range(1, 13) if not any(re.search(rf"\bR{n}\b", f"{s.name} {s.text}") for s in rules)],
            "numbers_nobody_said": {s.id: s.numbers_nobody_said for s in rules if s.numbers_nobody_said}, "sentences_left_out": [w.words for w in unused(said, rules)],
            "defaults": [{"text": s.text, "why": s.why, "asks": s.confirm_question} for s in rules if s.is_default],
            "about_merged": [s.text for s in rules if "merged" in s.text.lower()] + [c.model_dump() for c in draft.cases if "merged" in c.model_dump_json().lower()], "draft": draft.model_dump()}


def of_halden() -> tuple[Mold, list, list[Sample], str]:
    app = ROOT / "var" / "products" / HALDEN / "v1"
    mold, _ = kept("A")
    return mold, json.loads((app / "services.json").read_text()), [Sample(**s) for s in json.loads((app / "samples.json").read_text())], "7cdc4db"


async def opus(effort: str) -> dict:
    mold, services, samples, _ = of_halden()
    _, talk = kept("A")
    with tempfile.TemporaryDirectory() as tmp:
        store, source = Store(Path(tmp) / "h.db"), Store(ROOT / "var" / "harness.db")
        order = next(o for o in source.orders_of(HALDEN) if o.kind == "new_product")
        source.close()
        store.add_order(run_id=order.run_id, order_id=order.order_id, kind="new_product", product_id=HALDEN, client_name=order.client_name, request_text="", world=order.world,
                        virtual_now=order.virtual_now, model_gateway=None)
        examiner = Examiner(upstream=Upstream(ANTHROPIC_URL, os.environ["ANTHROPIC_API_KEY"]), checks_dir=HERE / f"checks-{effort}", stop_file=ROOT / "var" / "STOP", builder_models=DEFAULT_BUILD_MODELS,
                            most_usd=1.10, effort=effort)
        started = time.monotonic()
        suite, dest = await examiner.write_suite(OrderRun(store.order(order.run_id, order.order_id), store, Caps(order_usd=2.0)), mold=mold, conversation=talk.script(), services=services, samples=samples)
        stage = store.stages(order.run_id)[-1]
        store.close()
    calls = [json.loads(line) for line in (dest / "calls.jsonl").read_text().splitlines()]
    return {"usd": stage["cost_usd"], "seconds": round(time.monotonic() - started), "note": stage["note"], "checks": len(suite.checks),
            "uncovered": json.loads((dest / "coverage.json").read_text())["uncovered_rules"], "calls": [{k: c.get(k) for k in ("purpose", "prompt", "output", "usd", "seconds", "finish", "problem")} for c in calls]}


async def bugs() -> dict:
    """The same ten bugs against the old checks and the new ones."""
    _, _, _, commit = of_halden()
    found = {}
    for name, path in (("low", ROOT / "var" / "checks" / HALDEN / "v1" / "suite.json"), ("low, enough money", HERE / "checks-low" / HALDEN / "v1" / "suite.json"), ("high", HERE / "checks-high" / HALDEN / "v1" / "suite.json")):
        r = await plant(repo_path=ROOT / "var" / "repos" / HALDEN, commit=commit, version="1", suite=CheckSuite.model_validate_json(path.read_text()), gate=ReleaseGate(),
                        upstream=Upstream(OPENROUTER_URL, os.environ["OPEN_ROUTER_API_KEY"]), model_names=DEFAULT_LIVE_MODELS, say=lambda text: None)
        found[name] = {k: r[k] for k in ("checks", "planted", "caught", "model_usd", "failed_without_a_bug")} | {"missed": [f"{b['was']} -> {b['now']}" for b in r["bugs"] if not b["caught_by"]]}
    return found


if __name__ == "__main__":
    logging.disable(logging.INFO)
    read_env_file(ROOT / ".env")
    which = sys.argv[1]
    result = asyncio.run({"compare": compare, "neon-high": neon_high, "opus-high": lambda: opus("high"), "opus-low": lambda: opus("low"), "bugs": bugs}[which]())
    (HERE / f"{which}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(f"written: {which}.json")
