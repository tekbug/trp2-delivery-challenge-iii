import asyncio
import json
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from harness.contract import World as WorldAccess
from harness.discovery import CLOSING_QUESTION, OPENING_QUESTION, Discovery, people_in
from harness.models import GLM, GLM_FREE, NEON, NEON_NOT_URGENT, MeteredModel, ModelFailed, OutOfMoney, Purse, Upstream
from harness.mold import NO_REASON, Answered, Conversation, Corrections, DraftStatement, grounded, names_after_the_last, names_never_explained, numbers, sentences
from harness.orders import OrderRun
from harness.serve import serving
from harness.store import Caps, Store
from tests.fake_models import FakeMind
from twin.desk import Desk, Page, Seed
from twin.scenario import Person, Scenario
from twin.server import World

pytestmark = pytest.mark.anyio

PRICES = Path(__file__).resolve().parent.parent / "router" / "prices.json"
KEY = "sk-the-key-that-must-not-be-kept"
FACTORY, APP = "factory-token-of-the-library", "app-token-of-the-library"
REQUEST = "We lend tools to members. Late tools cost money."
LIBRARY = Scenario(
    name="tool-library", client_name="Tool Library", request_text=REQUEST, starts_at=datetime(2026, 12, 18, 9, tzinfo=UTC), orders=(), cases=(),
    returns_days_ago={}, practice=Seed([], [], {}), deadline_s=10,
    people=(Person("ada", "Ada", "manager", ((r"late", "L1: a late tool costs $2 a day. The first day late is free."), (r"long", "A loan is 7 days."))),
            Person("bo", "Bo", "workshop", ((r"broken", "L2: a broken tool is never charged to the member."),))))


def ask(persona_id: str, question: str, subject: str = "money") -> dict:
    return {"subject": subject, "persona_id": persona_id, "question": question, "why": "the fee"}


def asks(*questions: dict) -> dict:
    return {"questions": list(questions), "enough": False}


ENOUGH = {"questions": [], "enough": True}
ROUND = asks(ask("ada", "What does a late tool cost?"), ask("bo", "What happens with a broken tool?"))


def line(text: str, *said_in: str, why: str = "", name: str = "", confirm: tuple[str, str] = ("", ""), **more) -> dict:
    return {"kind": "rule", "name": name, "text": text, "said_in": list(said_in), "why": why, "confirm_with": confirm[0],
            "confirm_question": confirm[1]} | more


LATE = line("A late tool costs $2 a day, and the first day late is free.", "3.1", "3.2", name="L1")
BROKEN = line("A broken tool is never charged.", "4.1", name="L2")
SCOPE = line("The app handles loans of tools to members and charges for late ones.", "0.1", "0.2")
SMALL_TALK = line("People who do not know say so.", "1.1", "1.2")
CRACKED = {"case": "a cracked tool", "first": "send another one", "if_not_possible": "refund it", "ends": "solved", "said_in": ["5.1"], "ask": ""}
WHOLE = {"purpose": "Lending tools.", "cases": [CRACKED], "statements": [SCOPE, LATE, BROKEN, SMALL_TALK]}
NO_CHANGES = {"cases": [], "statements": []}


class Case:
    def __init__(self, tmp_path: Path, mind: FakeMind):
        self.tmp_path = tmp_path
        self.mind = mind
        self.world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
        self.world.order_id = "order-1"
        self.store = Store(tmp_path / "harness.db", tmp_path / "traces")
        self.options: dict = {}

    @property
    def kept(self) -> Path:
        return self.tmp_path / "conversations" / "tool-library" / "order-1"

    @asynccontextmanager
    async def ready(self, kind: str = "new_product"):
        async with serving(self.world.app) as world_url, serving(self.mind.app) as mind_url:
            self.store.add_order(run_id="run-1", order_id="order-1", kind=kind, product_id="tool-library", client_name="Tool Library",
                                 request_text=REQUEST, virtual_now="2026-12-18T09:00:00Z", model_gateway=None,
                                 world=WorldAccess(mcp_url=f"{world_url}/mcp", factory_token=FACTORY, app_token=APP))
            stage = Discovery(upstream=Upstream(f"{mind_url}/v1", KEY), prices=PRICES, keep=self.tmp_path / "conversations",
                              stop_file=self.tmp_path / "STOP", **{"pause_s": 0.01} | self.options)
            try:
                yield lambda: stage.run(OrderRun(self.store.order("run-1", "order-1"), self.store, Caps()))
            finally:
                self.mind.released.set()

    async def discover(self):
        async with self.ready() as run:
            return await run()

    def stage(self) -> dict:
        return self.store.stages("run-1")[-1]


def case(tmp_path, *rounds, draft=WHOLE, corrections=NO_CHANGES, **mind) -> Case:
    return Case(tmp_path, FakeMind({"NextQuestions": [*rounds, ENOUGH], "Draft": [draft], "Corrections": [corrections]}, **mind))


async def test_every_rule_points_at_who_said_it(tmp_path):
    it = case(tmp_path, ROUND)
    mold = await it.discover()
    late = next(s for s in mold.statements if s.name == "L1")
    assert [(w.who, w.words) for w in late.said] == [("Ada, manager", "L1: a late tool costs $2 a day."), ("Ada, manager", "The first day late is free.")]
    assert late.said[0].asked == "What does a late tool cost?" and not late.is_default
    assert {s.name for s in mold.services} == set(Desk.TOOLS)
    stage = it.stage()
    assert (stage["stage"], stage["outcome"], stage["cost_usd"]) == ("discovery", "passed", 0.004)
    page = (it.kept / "MOLD.md").read_text()
    assert "Ada, manager, answer 3.1" in page and "in the request" in page
    assert "What does a late tool cost?" in (it.kept / "conversation.md").read_text()


async def test_a_rule_nobody_said_is_marked_as_our_default(tmp_path):
    ours = line("The app never charges more than the tool is worth.", why="The least harm if we are wrong.")
    it = case(tmp_path, ROUND, draft=WHOLE | {"statements": [*WHOLE["statements"], ours]})
    mold = await it.discover()
    assert [s.text for s in mold.statements if s.is_default] == [ours["text"]]
    assert "Our default. Nobody said this." in (it.kept / "MOLD.md").read_text()
    assert [s["default"] for s in json.loads((it.kept / "mold.json").read_text())["statements"]] == [False, False, False, False, True]


async def test_a_source_that_does_not_exist_is_sent_back_and_then_not_believed(tmp_path):
    made_up = line("Members may keep a tool for a year.", "9.1")
    it = case(tmp_path, ROUND, draft=WHOLE | {"statements": [*WHOLE["statements"], made_up]})
    mold = await it.discover()
    assert "M5 points at 9.1, which nobody said." in it.mind.prompts("Corrections")[0]
    assert mold.statements[-1].is_default and "It was said to rest on 9.1, but nobody said that." in mold.statements[-1].why


async def test_a_number_nobody_said_is_sent_back_and_then_flagged(tmp_path):
    wrong = LATE | {"text": "A late tool costs $3 a day."}
    draft = WHOLE | {"statements": [SCOPE, wrong, BROKEN, SMALL_TALK]}
    it = case(tmp_path, ROUND, draft=draft)
    mold = await it.discover()
    assert "M2 has numbers that are not in the sentences it rests on: 3." in it.mind.prompts("Corrections")[0]
    assert mold.statements[1].numbers_nobody_said == ["3"]
    fixed = case(tmp_path / "fixed", ROUND, draft=draft, corrections={"cases": [], "statements": [LATE | {"replaces": "M2"}]})
    mold = await fixed.discover()
    assert mold.statements[1].text == LATE["text"] and mold.statements[1].numbers_nobody_said == [] and len(mold.statements) == 4


async def test_what_was_said_and_left_out_is_sent_back_and_then_listed(tmp_path):
    forgetful = WHOLE | {"statements": [SCOPE, LATE, SMALL_TALK]}
    it = case(tmp_path, ROUND, draft=forgetful)
    mold = await it.discover()
    assert "4.1 L2: a broken tool is never charged to the member." in it.mind.prompts("Corrections")[0].split("What the check found")[1]
    assert [w.words for w in mold.unused] == ["L2: a broken tool is never charged to the member."]
    better = case(tmp_path / "better", ROUND, draft=forgetful, corrections={"cases": [], "statements": [BROKEN | {"replaces": ""}]})
    mold = await better.discover()
    assert mold.statements[-1].name == "L2" and mold.unused == []


async def test_a_default_that_can_be_asked_is_asked(tmp_path):
    guess = line("A loan is 14 days.", why="Common.", confirm=("ada", "How long is a loan?"))
    it = case(tmp_path, ROUND, draft=WHOLE | {"statements": [*WHOLE["statements"], guess]},
              corrections={"cases": [CRACKED | {"ends": "waiting"}], "statements": [line("A loan is 7 days.", "7.1", replaces="M5")]})
    mold = await it.discover()
    assert it.world.asked[-1].question == "How long is a loan?"
    assert "7.1 A loan is 7 days." in it.mind.prompts("Corrections")[0]
    assert (mold.statements[4].text, mold.statements[4].is_default) == ("A loan is 7 days.", False)
    assert [c.ends for c in mold.cases] == ["waiting"], "a case that ends differently now replaces the old one"
    assert "- **a cracked tool** First: send another one If that is not possible: refund it It ends: waiting" in mold.as_markdown()


async def test_a_case_that_nobody_settled_is_asked_about_until_someone_knows(tmp_path):
    lost = {"case": "a lost tool, long after", "first": "leave it to a person", "if_not_possible": "", "ends": "with a person", "said_in": [], "ask": "bo"}
    it = case(tmp_path, ROUND, draft=WHOLE | {"cases": [CRACKED, lost, lost | {"case": "a stolen tool", "ask": "nobody-we-know"}]})
    mold = await it.discover()
    asked = [(a.persona_id, a.question) for a in it.world.asked if "in this case" in a.question]
    assert [p for p, q in asked if "a lost tool" in q] == ["bo", "ada"], "bo does not know, so ada is asked too"
    assert sorted(p for p, q in asked if "a stolen tool" in q) == ["ada", "bo"] and len(asked) == 4
    sent_back = it.mind.prompts("Corrections")[0]
    assert "about the cases that nobody had settled" in sent_back
    assert "the customer's wish settles it" in sent_back and sent_back.count("- a stolen tool") == 1 and "- a cracked tool" not in sent_back
    assert mold.as_markdown().count("nobody said what happens first") == 2


async def test_everyone_is_asked_what_success_is_first_and_what_we_forgot_before_enough(tmp_path):
    it = case(tmp_path, ROUND)
    await it.discover()
    asked = [(a.persona_id, a.question) for a in it.world.asked]
    assert asked[:2] == [("ada", OPENING_QUESTION), ("bo", OPENING_QUESTION)]
    assert asked[4:] == [("ada", CLOSING_QUESTION), ("bo", CLOSING_QUESTION)]
    assert len(it.mind.prompts("NextQuestions")) == 3, "it may follow up on what the closing question brought"


HANDBOOK = Page("lending", "Lending", "L3: a member under 16 borrows only with a parent's card.\n" + "We like tools and the people who use them. " * 5)


async def test_the_clients_own_pages_are_read_before_anyone_is_asked(tmp_path):
    under_16 = line("A member under 16 needs a parent's card.", "1.1", name="L3")
    it = case(tmp_path, ROUND, ENOUGH, draft={"purpose": "Lending tools.", "cases": [], "statements": [under_16]})
    it.world.practice = Desk(Seed([], [], {}, (HANDBOOK,)))
    it.world._apps[FACTORY] = it.world._server(it.world.practice, factory=True)
    mold = await it.discover()
    assert mold.statements[0].said[0].who == "policy_read lending" and "L3" in mold.statements[0].said[0].words
    assert "A page that the client keeps: policy_read lending" in it.mind.prompts("NextQuestions")[0]
    assert all(a.persona_id in ("ada", "bo") for a in it.world.asked), "a page cannot be asked anything"
    assert it.store.stages("run-1")[0]["note"].startswith(f"{len(it.world.asked)} questions")


async def test_a_page_is_not_an_answer_and_does_not_use_up_a_question(tmp_path):
    many = [asks(*(ask("ada", f"What about late tools, case {i}-{j}?") for j in range(12))) for i in range(8)]
    it = case(tmp_path, *many)
    it.world.practice = Desk(Seed([], [], {}, (HANDBOOK,)))
    it.world._apps[FACTORY] = it.world._server(it.world.practice, factory=True)
    await it.discover()
    assert len(it.world.asked) == 48, "as many as without the page"

    silent = case(tmp_path / "silent", ENOUGH)
    silent.world.practice = Desk(Seed([], [], {}, (HANDBOOK,)))
    silent.world._apps[FACTORY] = silent.world._server(silent.world.practice, factory=True)
    silent.world.order_id, silent.world.scenario = "order-1", replace(LIBRARY, people=())
    with pytest.raises(ModelFailed, match="none of the client's people answered"):
        await silent.discover()


async def test_code_keeps_track_of_the_subjects_nobody_was_asked_about(tmp_path):
    it = case(tmp_path, asks(ask("ada", "What does a late tool cost?", "money"), ask("nobody", "What breaks?", "systems")))
    await it.discover()
    first, second = it.mind.prompts("NextQuestions")[:2]
    assert "\n- money: " in first and "\n- systems: " in first
    assert "\n- money: " not in second and "\n- systems: " in second, "a question nobody answered covers nothing"


async def test_the_interviewer_hears_which_answers_came_back_word_for_word(tmp_path):
    it = case(tmp_path, asks(ask("ada", "What does a late tool cost?"), ask("ada", "When is a tool late?"), ask("bo", "What happens with a broken tool?")))
    await it.discover()
    second = it.mind.prompts("NextQuestions")[1]
    assert "ada, to 2 questions: “L1: a late tool costs $2 a day." in second
    assert "bo, to" not in second, "an answer given once is no repeat"


async def test_a_restart_asks_nothing_twice(tmp_path):
    it = case(tmp_path, ROUND, hang_on="Draft")
    async with it.ready() as run:
        first = asyncio.create_task(run())
        async with asyncio.timeout(10):
            while not it.mind.prompts("Draft"):
                await asyncio.sleep(0.01)
        first.cancel()
        await asyncio.gather(first, return_exceptions=True)
        assert it.stage()["outcome"] == "failed" and len(it.world.asked) == 6
        it.mind.hang_on = ""
        mold = await run()
        assert len(it.world.asked) == 6 and len(mold.statements) == 4
        calls = len(it.mind.bodies)
        assert (await run()).statements == mold.statements
        assert len(it.mind.bodies) == calls, "a finished mold is not written again"


async def test_questions_stop_at_the_worlds_limit_with_room_to_confirm(tmp_path):
    many = [asks(*(ask("ada", f"What about late tools, case {i}-{j}?") for j in range(12))) for i in range(8)]
    it = case(tmp_path, *many)
    await it.discover()
    assert len(it.world.asked) == 48
    assert [a.question for a in it.world.asked[-2:]] == [CLOSING_QUESTION] * 2


async def test_a_question_the_world_would_refuse_is_kept_as_not_answered(tmp_path):
    it = case(tmp_path, asks(ask("ada", "x" * 501), ask("nobody", "Hello?"), *ROUND["questions"]),
              draft=WHOLE | {"statements": [SCOPE, line("It costs $2 a day.", "5.1", "5.2"), line("Never charged.", "6.1"), SMALL_TALK]})
    mold = await it.discover()
    assert [a.refused for a in it.store.answers(it.store.order("run-1", "order-1"))[2:6]] == [True, True, False, False]
    assert "this one has 501" in it.store.answers(it.store.order("run-1", "order-1"))[2].answer, "our own check stopped it"
    assert len(it.world.asked) == 6
    assert mold.statements[1].said[0].who == "Ada, manager"


async def test_the_interview_stops_while_there_is_money_for_the_mold(tmp_path):
    endless = [asks(ask("ada", f"What about late tools, case {i}?")) for i in range(8)]
    it = case(tmp_path, *endless, cost=0.015)
    await it.discover()
    stage = it.stage()
    assert stage["outcome"] == "passed" and "stopped early to leave money" in stage["note"]
    assert 0 < len(it.mind.prompts("NextQuestions")) < 8
    assert stage["cost_usd"] <= 0.18


async def test_no_reply_may_cost_more_than_is_left(tmp_path):
    it = case(tmp_path, ROUND, cost=0.01)
    it.options = {"askers": (NEON,), "writers": (NEON,)}
    await it.discover()
    spent = 0.0
    for body in it.mind.bodies:
        assert spent + body["max_tokens"] * 15 / 1_000_000 <= 0.18
        spent += 0.01


async def test_the_half_price_offer_may_write_twice_as_much(tmp_path):
    most = {}
    for name, writer in (("half", NEON_NOT_URGENT), ("full", NEON)):
        it = case(tmp_path / name, ROUND)
        it.options = {"writers": (writer,), "most_usd": 0.155}
        await it.discover()
        most[name] = next(b["max_tokens"] for b in it.mind.bodies if b["response_format"]["json_schema"]["name"] == "Draft")
    assert most["half"] > 1.9 * most["full"]


async def test_a_round_of_questions_that_runs_away_is_cut_and_tried_again(tmp_path):
    it = case(tmp_path, ROUND, ROUND, cut_off=("NextQuestions", 1))
    await it.discover()
    assert {b["max_tokens"] for b in it.mind.bodies if b["model"] == GLM_FREE.model} == {4000}
    assert len(it.world.asked) == 6 and "stopped early" not in it.stage()["note"]


async def test_a_mold_cut_off_by_the_money_fails_and_is_not_paid_for_twice(tmp_path):
    it = case(tmp_path, ROUND, cut_off=("Draft", 9))
    it.options = {"writers": (NEON,)}
    with pytest.raises(OutOfMoney, match="all that the money allowed"):
        await it.discover()
    assert len(it.mind.prompts("Draft")) == 1 and it.store.mold(it.store.order("run-1", "order-1")) is None
    last = json.loads((it.kept / "calls.jsonl").read_text().splitlines()[-1])
    assert "statements" in last["cut_off"], "what was paid for can be read"


async def test_too_little_money_for_a_mold_fails_the_stage(tmp_path):
    it = case(tmp_path, ROUND)
    it.options = {"most_usd": 0.06, "mold_usd": 0.0, "review_usd": 0.0}
    it.mind.cost = 0.012
    with pytest.raises(OutOfMoney):
        await it.discover()
    assert it.stage()["outcome"] == "failed" and "too little for the mold" in it.stage()["note"]
    assert "What does a late tool cost?" in (it.kept / "conversation.md").read_text(), "what people said is kept"


async def test_a_call_with_no_answer_is_counted_at_its_most(tmp_path):
    it = case(tmp_path, ROUND, hang_on="NextQuestions")
    it.options = {"seconds": 0.5, "askers": (NEON,)}
    with pytest.raises(TimeoutError):
        await it.discover()
    stage = it.stage()
    assert (stage["outcome"], stage["note"]) == ("failed", "ran past its 0.5 seconds")
    assert 0.05 < stage["cost_usd"] <= 0.18


async def test_a_busy_model_and_an_unreadable_reply_are_tried_again(tmp_path):
    it = case(tmp_path, ROUND, refuse_first=1)
    it.mind.replies["Draft"] = ["Sure! Here is the mold:", WHOLE]
    mold = await it.discover()
    assert len(mold.statements) == 4
    assert "could not be read" in it.mind.prompts("Draft")[1]


async def test_a_model_that_stays_down_fails_the_stage(tmp_path):
    it = case(tmp_path, ROUND, refuse_first=99)
    with pytest.raises(ModelFailed):
        await it.discover()
    assert it.stage()["outcome"] == "failed" and "503" in it.stage()["note"] and it.stage()["cost_usd"] == 0


async def test_glm_asks_and_neon_writes(tmp_path):
    it = case(tmp_path, ROUND, down=(GLM_FREE.model,))
    it.options = {"writer_effort": "high"}
    await it.discover()
    asked = [(b["response_format"]["json_schema"]["name"], b["model"], b.get("provider", {}).get("only")) for b in it.mind.bodies]
    assert asked == ([("NextQuestions", GLM_FREE.model, None)] * 2 + [("NextQuestions", GLM.model, ["z-ai"])] * 3
                     + [("Draft", NEON.model, ["google-ai-studio/flex"])])
    assert [b["reasoning"]["effort"] for b in it.mind.bodies] == ["low"] * 5 + ["high"]
    nobody_cheap = case(tmp_path / "down", ROUND, down=(GLM_FREE.model, GLM.model, "google-ai-studio/flex"))
    assert len((await nobody_cheap.discover()).statements) == 4
    order = [(b["model"], b.get("provider", {}).get("only")) for b in nobody_cheap.mind.bodies]
    flex, full = (NEON.model, [*NEON_NOT_URGENT.providers]), (NEON.model, [*NEON.providers])
    assert order == [(GLM_FREE.model, None)] * 2 + [(GLM.model, ["z-ai"])] * 2 + [flex] * 2 + [full] * 3 + [flex] * 2 + [full]


async def test_what_someone_says_again_is_one_source(tmp_path):
    again = asks(ask("ada", "Is the first late day charged?"))
    it = case(tmp_path, ROUND, again, draft=WHOLE | {"statements": [SCOPE, LATE | {"said_in": ["3.1", "5.1", "3.2", "5.2"]}, BROKEN]})
    mold = await it.discover()
    assert [w.ref for w in mold.statements[1].said] == ["3.1", "3.2"]
    assert "(says again: 3.1, 3.2)" in it.mind.prompts("Draft")[0]


async def test_a_person_can_stop_it(tmp_path):
    it = case(tmp_path, ROUND, hang_on="NextQuestions")
    async with it.ready() as run:
        going = asyncio.create_task(run())
        async with asyncio.timeout(10):
            while not it.mind.bodies:
                await asyncio.sleep(0.01)
        (tmp_path / "STOP").touch()
        it.mind.released.set()
        for attempt in (going, run()):
            with pytest.raises(Exception, match="stopped by a person"):
                await attempt
            assert it.stage()["note"] == "stopped by a person"
    assert len(it.world.asked) == 2 and len(it.mind.bodies) == 1, "nothing starts while the file is there"


async def test_nobody_answering_is_a_failure_and_not_a_mold_of_guesses(tmp_path):
    it = case(tmp_path, asks(ask("nobody", "Hello?")))
    it.world.scenario = Scenario(**{**vars(LIBRARY), "people": ()})
    with pytest.raises(ModelFailed, match="none of the client's people"):
        await it.discover()


async def test_a_change_order_does_not_get_a_fresh_mold(tmp_path):
    it = case(tmp_path, ROUND)
    async with it.ready(kind="change") as run:
        with pytest.raises(ValueError, match="a change starts from the mold"):
            await run()
    assert it.mind.bodies == []


async def test_no_key_or_token_is_kept(tmp_path):
    it = case(tmp_path, ROUND)
    it.world.scenario = Scenario(**{**vars(LIBRARY), "people": (Person("ada", "Ada", "manager", ((r"late", f"Use {FACTORY}. Late is $2."),)), LIBRARY.people[1])})
    await it.discover()
    files = [p for p in tmp_path.rglob("*") if p.is_file() and ".db" not in p.name]
    assert len(files) >= 6
    for path in files:
        assert not any(secret in path.read_text() for secret in (KEY, FACTORY, APP)), path


async def test_the_most_a_model_may_write_fits_the_money(tmp_path):
    purse = Purse(0.01)
    model = MeteredModel(Upstream("http://unused.invalid", KEY), NEON, PRICES, purse)
    with pytest.raises(OutOfMoney):
        await model.ask([{"role": "user", "content": "x" * 30_000}], Corrections, purpose="a test", least_tokens=100)
    assert purse.calls == [], "nothing was sent"


def test_glm_is_pinned_as_the_router_pins_it():
    settings = json.loads((PRICES.parent / "models.json").read_text())["providers"]["openrouter"]["modelOverrides"][GLM.model]
    assert settings["compat"]["openRouterRouting"] == {"only": [*GLM.providers], "allow_fallbacks": False}


def test_a_gap_in_the_clients_numbering_is_noticed():
    def told(*answers: str) -> dict:
        return Conversation("Client", "One.", {}, [Answered(i, "ada", "Q?", "", a) for i, a in enumerate(answers, 1)]).rules_told()

    numbered = told("R1: yes.", "R2: no. R5: maybe.", "L1: a fee.")
    assert names_never_explained(numbered) == ["R3", "R4"] and names_after_the_last(numbered) == ["R6"]
    assert told("Room B2 is loud.", "B7 is quiet.", "We pay 50 dollars.") == {}


async def test_the_interviewer_is_told_of_a_gap_and_the_mold_keeps_it(tmp_path):
    it = case(tmp_path, ROUND)
    rules = tuple((topic, f"R{n}: rule {n}.") for n, topic in ((1, "late"), (2, "tool"), (4, "cost")))
    it.world.scenario = Scenario(**{**vars(LIBRARY), "people": (Person("ada", "Ada", "manager", rules), LIBRARY.people[1])})
    mold = await it.discover()
    assert "nobody has told us what these say: R3." in it.mind.prompts("NextQuestions")[1]
    assert mold.names_never_explained == ["R3"] and "we never heard: R3" in (it.kept / "MOLD.md").read_text()
    assert [a.question.split("rule ")[1].split(",")[0] for a in it.world.asked if "numbered" in a.question] == ["R3", "R5"]


async def test_everyone_is_asked_what_belongs_in_a_job_as_soon_as_one_person_names_it(tmp_path):
    it = case(tmp_path, asks(ask("ada", "Does anything run by itself?", "events")))
    people = (Person("ada", "Ada", "manager", ((r"by itself", "There is a schedule.late_list job each Friday."),)), Person("bo", "Bo", "workshop", ((r"late list", "Leave out members under 16."),)))
    it.world.scenario = Scenario(**{**vars(LIBRARY), "people": people})
    await it.discover()
    about = [(a.persona_id, a.answer) for a in it.world.asked if "schedule.late_list" in a.question]
    assert [who for who, _ in about] == ["ada", "bo"] and about[1][1] == "Leave out members under 16."
    assert "Leave out members under 16." in it.mind.prompts("NextQuestions")[1], "and the interviewer can follow up on it"


async def test_the_rule_after_the_last_one_we_heard_is_asked_for(tmp_path):
    it = case(tmp_path, ROUND)
    rules = tuple((topic, f"R{n}: rule {n}.") for n, topic in ((1, "late"), (2, "tool"), (3, "cost"), (4, "kits"), (5, "gifts")))
    it.world.scenario = Scenario(**{**vars(LIBRARY), "people": (Person("ada", "Ada", "manager", rules), LIBRARY.people[1])})
    mold = await it.discover()
    heard = " ".join(a.answer for a in it.world.asked)
    assert "R4: rule 4." in heard and "R5: rule 5." in heard and mold.names_never_explained == []
    assert len(it.world.asked) == 2 + 2 + 2 + 3, "R4, R5 and R6, which does not exist"


def test_sentences_and_numbers():
    assert sentences("R1: up to $2.50 a day. Day 0 is free!\n- Really?") == ["R1: up to $2.50 a day.", "Day 0 is free!", "- Really?"]
    assert numbers("R5 says $1,250.00, day 31 and 15%.") == {"1250", "31", "15"}


def test_a_question_that_was_refused_is_no_source():
    talk = Conversation("Client", "One.", {"ada": "Ada"}, [Answered(1, "ada", "Q?", "", "404 nobody", refused=True)])
    assert list(talk.said()) == ["0.1"] and "Not answered: 404 nobody" in talk.script()


def test_people_are_found_wherever_the_view_keeps_them():
    assert people_in({"run": {"cast": [{"persona_id": "ada", "name": "Ada", "role": "manager"}, {"persona_id": "bo"}]}, "n": 3}) == {
        "ada": "Ada, manager", "bo": "bo"}


def test_a_default_without_a_reason_says_so():
    assert grounded(DraftStatement(**line("Something.")), "M1", {}).why == NO_REASON
