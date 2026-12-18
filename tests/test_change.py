import asyncio
import json
import os
import signal
from dataclasses import replace
from pathlib import Path

import pytest

from harness.change import Amended, what_to_look_at_again
from harness.carry import carry_over
from harness.deploy import ProcessManager
from harness.discovery import Discovery
from harness.gate import CheckOutcome, GateReport
from harness.judge import CheckCase, CheckSuite, DeliveryStep, MockResponse, unlike_the_real
from harness.models import OutOfMoney, Upstream
from harness.orders import OrderRun
from harness.pipeline import BuildConfig, BuildPipeline
from harness.serve import serving
from harness.store import Caps, Store
from tests.conftest import call_in, open_door, order, until, until_state
from tests.fake_models import FakeMind
from tests.test_discovery import ENOUGH, LATE, NO_CHANGES, ROUND, WHOLE, ask, asks, line
from tests.test_gate import _suite
from tests.test_pipeline import APP, FACTORY, LIBRARY, PRICES, REQUEST, WORKING_TEST, ScriptedStageRunner
from twin.desk import Desk, Seed
from twin.server import World

pytestmark = pytest.mark.anyio

CHANGE = "From now on a late tool costs $5 a day. Everything else stays the same."
BEFORE, AFTER = "2026-12-18T09:30:00+00:00", "2026-12-18T11:00:00+00:00"
CHANGED_AT = "2026-12-18T10:00:00+00:00"

LENDING_APP = """from base import Reply, action_key

FEE = %d


async def handle(ctx):
    if ctx.kind == "approval.decided":
        saved = ctx.load_state("waiting", ctx.payload["approval_id"])
        return Reply("handled", f"charged ${saved.value['fee']} by rules {ctx.version}")
    loan = ctx.payload["loan_id"]
    ctx.save_state("waiting", f"A-{loan}", {"fee": FEE})
    return Reply("deferred", f"asks for ${FEE} by rules {ctx.version}")


async def hand_over(ctx):
    return Reply("handled", f"{ctx.payload['loan_id']} is with a person")
"""


def writes(fee: int, usd: float = 0.10):
    def action(product: Path, work) -> None:
        (product / "app.py").write_text(LENDING_APP % fee)
        (product / "tests" / "test_app.py").write_text(
            f"import unittest\nimport app\n\n\nclass T(unittest.TestCase):\n    def test_fee(self):\n        self.assertEqual(app.FEE, {fee})\n")
        work.outcome, work.cost_usd = "passed", usd

    return action


def amended(*statements: dict, cases: tuple = (), gone: tuple = ()) -> dict:
    return {"statements": list(statements), "cases": list(cases), "gone": list(gone)}


FIVE = line("A late tool costs $5 a day, and the first day late is free.", "5.1", replaces="M2") | {"name": ""}
SAME = line("Everything else stays as it was.", "5.2", replaces="")


class FakeGate:
    def __init__(self, *reports):
        self.reports = list(reports)
        self.seen = []

    async def evaluate(self, *, suite, version, **_):
        self.seen.append((version, [c.id for c in suite.checks]))
        failed = self.reports.pop(0) if self.reports else []
        results = [CheckOutcome(check_id=f"C{i}", title="", covers_rules=[], moves_money=money, is_safety=False, runs=1, passed_runs=0, passed=False,
                                symptom=symptom, details=[]) for i, (symptom, money) in enumerate(failed)]
        return GateReport(not failed, 10, 10 - len(failed), 2, "", [], results, [s for s, _ in failed])


class FakeExaminer:
    model = "claude-opus-5-5"

    def __init__(self, checks_dir: Path, takes_s: float = 0.0, fails_at: int = 0):
        self.checks_dir, self.takes_s, self.fails_at = checks_dir, takes_s, fails_at
        self.asked, self.looked_at, self.before, self.corrects, self.tells, self.checks, self.shaped = [], [], [], None, {}, [], []

    async def write_suite(self, run, *, version, earlier, conversation, **_):
        self.asked.append((version, earlier is not None, conversation))
        with run.stage("judge", harness="fake", model="fake", most_usd=0.34) as work:
            await asyncio.sleep(self.takes_s)
            if version == self.fails_at:
                raise OutOfMoney("no money for the checks")
            work.cost_usd = 0.2
        return CheckSuite(product_id=run.order.product_id, version=version, examiner_model="fake", checks=self.checks), self.checks_dir

    async def second_look(self, run, *, suite, failed, before=None, **_):
        self.looked_at.append([*failed])
        self.before.append(before or {})
        return (self.corrects(suite), {}) if self.corrects else (suite, self.tells)

    async def in_real_shape(self, run, *, suite, samples, **_):
        self.shaped.append([*unlike_the_real(suite.checks, samples)])
        return suite


class Workshop:
    """The whole harness with real app processes. Only the models, the builder and the gate are stand-ins."""

    def __init__(self, tmp_path: Path, *builds, amendments=(), gate=None, questions=(ROUND, ENOUGH), examiner_takes_s=0.0):
        self.path = tmp_path
        self.mind = FakeMind({"NextQuestions": list(questions), "Draft": [WHOLE], "Corrections": [NO_CHANGES], "Amended": list(amendments)})
        self.world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
        self.stages = ScriptedStageRunner(builds)
        self.deployer = ProcessManager(tmp_path / "products", restart_pause_s=0.05)
        self.examiner, self.gate = FakeExaminer(tmp_path / "checks", examiner_takes_s), gate or FakeGate()

    async def __aenter__(self):
        self._servers = [serving(self.world.app), serving(self.mind.app)]
        self.world_url, mind_url = [await s.__aenter__() for s in self._servers]
        discovery = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES, keep=self.path / "conversations", stop_file=self.path / "STOP", pause_s=0.01)
        self.pipeline = BuildPipeline(discovery=discovery, stages=self.stages, deployer=self.deployer, stop_file=self.path / "STOP", examiner=self.examiner,
                                      gate=self.gate, config=BuildConfig(products_dir=self.path / "repos"))
        return self

    async def __aexit__(self, *error):
        self.mind.released.set()
        await self.pipeline.close()
        await self.deployer.close()
        for server in reversed(self._servers):
            await server.__aexit__(*error)

    def order(self, name="build", **more):
        self.world.order_id = f"tool-library-{name}"
        return order(order_id=self.world.order_id, client_name="Tool Library", request_text=REQUEST, virtual_now="2026-12-18T09:00:00+00:00",
                     world={"mcp_url": f"{self.world_url}/mcp", "factory_token": FACTORY, "app_token": APP}) | more

    async def first_app(self, sim) -> str:
        product = (await sim.call("submit_order", **self.order()))["product_id"]
        await until_state(sim, "live", "tool-library-build")
        return product

    def change(self, product: str):
        return self.order("change", kind="change", product_id=product, request_text=CHANGE, virtual_now=CHANGED_AT)


def loan(product: str, number: int, at: str, kind="loan.created", **payload) -> dict:
    return {"product_id": product, "request_id": f"r-{kind}-{number}-{at}", "kind": kind, "virtual_now": at, "payload": payload or {"loan_id": f"L{number}"}}


async def final(door, product, request) -> dict:
    async def outcome():
        return door.store.delivery(product, request["request_id"])["final_outcome"]

    return json.loads(await until(outcome, 10))


async def test_a_red_check_is_looked_at_before_a_repair_and_again_when_the_repair_did_not_fix_it(tmp_path):
    red = [("It pays too much, or it charges twice.", True)]
    for corrects, gate, ends, builds in ((lambda suite: suite.model_copy(update={"checks": [_suite().checks[1], *suite.checks[1:]]}), FakeGate(red), "live", 1),
                                         (None, FakeGate(red, red), "failed", 2)):
        here = tmp_path / ends
        async with Workshop(here, writes(2), writes(2), gate=gate) as shop:
            shop.examiner.corrects, shop.examiner.tells, shop.examiner.checks = corrects, {"C0": "It charges twice."}, _suite().checks[:1]
            async with open_door(here / "door", shop.pipeline) as door, call_in(door) as sim:
                await sim.call("submit_order", **shop.order())
                await until_state(sim, ends, "tool-library-build")
                assert shop.examiner.looked_at == [["C0"]] * builds and len(shop.stages.calls) == builds, "nothing new was learned the second time, so it stops"
                if ends == "live":
                    assert "corrected 1" in shop.world.release["notes"] and door.store.kept(door.store.latest_order("tool-library-build"), "suite")["checks"][0]["id"] == "CHK-SAFE"
                else:
                    assert "It charges twice." in shop.stages.calls[1].prompt and "pays too much" not in shop.stages.calls[1].prompt, "one clear fault, not a list of them"
                    assert shop.examiner.before == [{}, {"C0": "It charges twice."}], "the second time, the examiner hears what it told the builder"



async def test_a_live_version_whose_services_answer_unlike_its_checks_is_repaired_once_while_live(tmp_path):
    made_up = CheckCase(id="C1", title="a late fee", covers_rules=["M2"], symptom_if_failed="It charges the wrong fee.",
                        world_responses=[MockResponse(tool="loans_get", response={"loan": {"id": "L1", "fee_usd": 2}})],
                        deliveries=[DeliveryStep(kind="loan.created", virtual_now=BEFORE, payload={"loan_id": "L1"})], assertions=[])
    async with Workshop(tmp_path, writes(2), writes(3)) as shop:
        shop.examiner.checks = [made_up]
        shop.pipeline.config = replace(shop.pipeline.config, live_look_s=0.05)
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            first, built = door.store.live_release(product), door.store.released(product)[0]["commit_sha"]
            heard = [{"step": "world.answered", "detail": {"tool": "loans_get", "args": {"loan_id": f"L{n}"}, "output": {"loan": {"id": f"L{n}", "days_late": n}}}}
                     for n in (1, 2)]
            with (shop.deployer.data_root / product / "steps-v1.jsonl").open("a") as trace:
                trace.write("".join(json.dumps(h) + "\n" for h in heard))

            async def repaired():
                live = door.store.live_release(product)
                return live if live.url != first.url else None

            now = await until(repaired, 10)
            assert now.version == "1" and [r["commit_sha"] != built for r in door.store.released(product)] == [True], "the same rules and the same order, from a new build"
            assert shop.examiner.shaped == [["C1"]], "code found the check whose answer no real one is like"
            prompt = shop.stages.calls[1].prompt
            assert prompt.startswith("Correct the client's application") and "fee_usd" not in prompt, "the builder hears of the real answers, never of the check"
            assert "days_late" in (tmp_path / "repos" / product / "samples.json").read_text()
            assert (await sim.call("deliver", **loan(product, 1, BEFORE)))["summary"] == "asks for $3 by rules 1"
            await asyncio.sleep(0.3)
            assert len(shop.stages.calls) == 2, "once for each version"


async def test_a_judge_that_always_has_something_new_to_say_still_stops(tmp_path):
    """The same check stays red: two looks, then it stops. A new check goes red every time: four builds, then it stops."""
    red = [(f"It pays too much, case {i}.", True) for i in range(5)]
    for name, gates, builds in (("same", [red[:1]] * 5, 3), ("growing", [red[:n] for n in range(1, 6)], 4)):
        async with Workshop(tmp_path / name, *[writes(2)] * 5, gate=FakeGate(*gates)) as shop:
            said = iter(range(100))

            async def second_look(run, *, suite, failed, **_):
                shop.examiner.looked_at.append([*failed])
                return suite, {check_id: f"Something new: {next(said)}." for check_id in failed}

            shop.examiner.second_look, shop.examiner.checks = second_look, _suite().checks[:1]
            async with open_door(tmp_path / name / "door", shop.pipeline) as door, call_in(door) as sim:
                await sim.call("submit_order", **shop.order())
                await until_state(sim, "failed", "tool-library-build")
                looks = [check_id for look in shop.examiner.looked_at for check_id in look]
                assert len(shop.stages.calls) == builds and max(map(looks.count, looks)) == 2, name

async def test_new_work_waits_for_the_new_rules_and_old_work_ends_by_the_old_ones(tmp_path):
    blocked = asyncio.Event()
    async with Workshop(tmp_path, writes(2), writes(5), amendments=[amended(FIVE, SAME)]) as shop:
        build = shop.stages.run

        async def slow_second_build(run, stage, product):
            if run.order.kind == "change":
                await blocked.wait()
            return await build(run, stage, product)

        shop.stages.run = slow_second_build
        async with open_door(tmp_path / "door", shop.pipeline, answer_without_version_s=0.2) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            assert (await sim.call("deliver", **loan(product, 1, BEFORE)))["summary"] == "asks for $2 by rules 1"
            await sim.call("submit_order", **shop.change(product))

            late = loan(product, 2, AFTER)
            waiting = await sim.call("deliver", **late)
            assert waiting["status"] == "deferred" and waiting["served_by_version"] == "" and "new rules" in waiting["summary"]
            old = await sim.call("deliver", **loan(product, 3, AFTER, kind="approval.decided", approval_id="A-L1"))
            assert old["summary"] == "charged $2 by rules 1", "the old version goes on with what it began while the new one is built"
            before = await sim.call("deliver", **loan(product, 4, BEFORE))
            assert before["served_by_version"] == "1", "it was opened before the change, and only arrived late"

            blocked.set()
            await until_state(sim, "live", "tool-library-change")
            assert (await final(door, product, late))["summary"] == "asks for $5 by rules 2"
            assert door.store.delivery(product, late["request_id"])["attempts"] == 1, "waiting is not a failed attempt"
            late_decision = await sim.call("deliver", **loan(product, 5, AFTER, kind="approval.decided", approval_id="A-L4"))
            assert late_decision["summary"] == "charged $2 by rules 1", "begun under the old rules, finished under them, also after the switch"
            new_decision = await sim.call("deliver", **loan(product, 6, AFTER, kind="approval.decided", approval_id="A-L2"))
            assert new_decision["summary"] == "charged $5 by rules 2"
            again = await sim.call("deliver", **loan(product, 1, AFTER) | {"request_id": "another id"})
            assert again["summary"] == "asks for $2 by rules 1", "the same request again gets the first result"
            assert shop.world.change_release["version"] == "2"
            assert [s["stage"] for s in door.store.stages("run-1")] == ["discovery", "judge", "build", "gate", "discovery", "judge", "build", "gate"]


async def test_the_change_starts_from_the_mold_the_checks_and_the_code_that_are_live(tmp_path):
    async with Workshop(tmp_path, writes(2), writes(5), amendments=[amended(FIVE, SAME)], questions=(ROUND, ENOUGH, asks(ask("ada", "Is the first late day still free?")))) as shop:
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            await sim.call("submit_order", **shop.change(product))
            await until_state(sim, "live", "tool-library-change")
            change = door.store.order("run-1", "tool-library-change")
            first, second = door.store.newest_mold(product, but_of=change), door.store.mold(change)
        told = shop.mind.prompts("Amended")[0]
    rule = next(s for s in second.statements if s.id == "M2")
    assert (second.version, rule.name, rule.text) == (2, "L1", FIVE["text"])
    assert [w.who for w in rule.said] == ["Ada, manager"] * 2 + ["Tool Library"], "it rests on what was said before and on the change"
    assert not rule.numbers_nobody_said
    assert {s.id for s in second.statements} == {s.id for s in first.statements} | {"M5"}
    assert [c.id for c in second.changed] == ["M2", "M5"] and "$2" in second.changed[0].before and "$5" in second.changed[0].now
    assert "5.1 From now on a late tool costs $5 a day." in told and "**M2 (L1)** A late tool costs $2 a day" in told and "Question 6, to Ada" in told
    assert len(shop.world.asked) and shop.world.asked[-1].question == "Is the first late day still free?"
    assert [(v, has_earlier) for v, has_earlier, _ in shop.examiner.asked] == [(1, False), (2, True)]
    assert shop.stages.calls[1].prompt.startswith("Change the client's application")
    repo = tmp_path / "repos" / product
    assert "- Before: A late tool costs $2 a day" in (repo / "CHANGE.md").read_text()
    assert "FEE = 2" in (tmp_path / "products" / product / "v1" / "app.py").read_text()
    assert "FEE = 5" in (tmp_path / "products" / product / "v2" / "app.py").read_text()


async def test_code_finds_an_old_number_that_the_change_left_behind(tmp_path):
    stale = {"case": "a tool two days late", "first": "charge $2", "if_not_possible": "", "ends": "solved", "said_in": ["3.1"], "ask": ""}
    fixed = stale | {"first": "charge $5"}
    async with Workshop(tmp_path, writes(2), writes(5), amendments=[amended(FIVE), amended(SAME, cases=(fixed,))]) as shop:
        shop.mind.replies["Draft"] = [WHOLE | {"cases": [*WHOLE["cases"], stale]}]
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            await sim.call("submit_order", **shop.change(product))
            await until_state(sim, "live", "tool-library-change")
            mold = door.store.mold(door.store.order("run-1", "tool-library-change"))
        again = shop.mind.prompts("Amended")[1]
    assert "Case: a tool two days late was not changed and still says 2" in again
    assert "No statement uses these sentences of the change:\n5.2 Everything else stays the same." in again
    assert next(c for c in mold.cases if c.case == stale["case"]).first == "charge $5"
    assert next(s for s in mold.statements if s.id == "M2").text == FIVE["text"], "the first answer stands where the second says nothing"


async def test_when_a_change_fails_what_waited_for_it_goes_to_a_person(tmp_path):
    def breaks(product: Path, work) -> None:
        work.outcome, work.note, work.cost_usd = "failed", "the agent said nothing", 0.05

    async with Workshop(tmp_path, writes(2), breaks, breaks, breaks, amendments=[amended(FIVE, SAME)]) as shop:
        async with open_door(tmp_path / "door", shop.pipeline, answer_without_version_s=0.1) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            await sim.call("deliver", **loan(product, 1, BEFORE))
            await sim.call("submit_order", **shop.change(product))
            waited = await sim.call("deliver", **loan(product, 2, AFTER))
            assert waited["status"] == "deferred" and waited["served_by_version"] == ""
            await until_state(sim, "failed", "tool-library-change")
            assert (await final(door, product, loan(product, 2, AFTER)))["summary"] == "L2 is with a person"
            assert (await sim.call("deliver", **loan(product, 4, AFTER)))["summary"] == "L4 is with a person", "rules that the client took back decide nothing"
            assert (await sim.call("deliver", **loan(product, 5, AFTER, kind="loan.extended", loan_id="L4")))["summary"] == "L4 is with a person", "and it stays there"
            old = await sim.call("deliver", **loan(product, 3, AFTER, kind="approval.decided", approval_id="A-L1"))
            assert old["summary"] == "charged $2 by rules 1"
            assert shop.world.change_release is None


async def test_the_checks_are_written_while_the_change_is_built_but_before_a_first_app(tmp_path):
    async with Workshop(tmp_path, writes(2), writes(5), amendments=[amended(FIVE, SAME)], examiner_takes_s=0.3) as shop:
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            await sim.call("submit_order", **shop.change(product))
            await until_state(sim, "live", "tool-library-change")
            _, judge, build, _, _, judge_2, build_2, _ = door.store.stages("run-1")
    assert judge["finished_at"] <= build["started_at"], "a first app is not paid for when its checks cannot be written"
    assert build_2["started_at"] < judge_2["finished_at"], "a change is urgent"
    assert shop.stages.calls[1].most_usd == pytest.approx(0.50), "the judge's share was already set aside"


async def test_a_build_whose_checks_cannot_be_written_is_called_off(tmp_path):
    async with Workshop(tmp_path, writes(2), amendments=[amended(FIVE, SAME)], examiner_takes_s=0.2) as shop:
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            shop.examiner.fails_at, waits = 2, []

            async def builds_until_called_off(run, stage, product_path):
                with run.stage(stage.name, harness="pi-fake", model="router/auto", most_usd=stage.most_usd) as work:
                    waits.append(stage.name)
                    while not stage.is_off():
                        await asyncio.sleep(0.01)
                    work.outcome, work.note, work.cost_usd = "failed", "called off", 0.02
                return work

            shop.stages.run = builds_until_called_off
            await sim.call("submit_order", **shop.change(product))
            status = await until_state(sim, "failed", "tool-library-change")
            builds = [s for s in door.store.stages("run-1") if s["order_id"] == "tool-library-change" and s["stage"] == "build"]
    assert "no money for the checks" in status["note"], "the real reason, not that a build was called off"
    assert waits == ["build"] and builds[0]["cost_usd"] == pytest.approx(0.02), "one try, and only what it had used"


async def test_an_app_with_one_failed_check_never_goes_live(tmp_path):
    failure = ("It does not say which rule it used.", False)
    async with Workshop(tmp_path, writes(2), writes(2), writes(2), gate=FakeGate([failure, ("Another one.", False)], [failure], [failure])) as shop:
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            status = await until_state(sim, "failed", "tool-library-build")
            assert "gate failed (9/10 checks passed)" in status["note"] and not door.store.db.execute("select 1 from releases").fetchall()


async def test_an_app_that_stops_by_itself_comes_back_where_it_was(tmp_path):
    async with Workshop(tmp_path, writes(2)) as shop:
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            os.kill(shop.deployer.deployment(product, "1").process.pid, signal.SIGKILL)
            assert (await sim.call("deliver", **loan(product, 1, BEFORE)))["summary"] == "asks for $2 by rules 1"


async def test_after_a_restart_of_the_harness_both_versions_run_again(tmp_path):
    async with Workshop(tmp_path, writes(2), writes(5), amendments=[amended(FIVE, SAME)]) as shop:
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            await sim.call("deliver", **loan(product, 1, BEFORE))
            await sim.call("submit_order", **shop.change(product))
            await until_state(sim, "live", "tool-library-change")
        await shop.deployer.close()
        store = Store(tmp_path / "door" / "harness.db")
        await shop.pipeline.bring_back(store)
        store.close()
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            assert (await sim.call("deliver", **loan(product, 2, AFTER)))["summary"] == "asks for $5 by rules 2"
            assert (await sim.call("deliver", **loan(product, 3, AFTER, kind="approval.decided", approval_id="A-L1")))["summary"] == "charged $2 by rules 1"


async def test_an_interrupted_order_pays_for_nothing_twice(tmp_path):
    gate = FakeGate([("A member was charged twice.", True)])
    asked = {}

    async def stopped(**_):
        raise asyncio.CancelledError

    async with Workshop(tmp_path, writes(2), gate=gate) as shop:
        real, gate.evaluate = gate.evaluate, stopped
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())

            async def built():
                return len(door.store.stages("run-1")) == 4 and door.store.stages("run-1")[-1]["finished_at"]

            await until(built)
            await asyncio.sleep(0.2)
        asked = len(shop.mind.bodies), len(shop.examiner.asked), len(shop.stages.calls)
        gate.evaluate, gate.reports = real, []
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            await until_state(sim, "live", "tool-library-build")
            assert (len(shop.mind.bodies), len(shop.examiner.asked), len(shop.stages.calls)) == asked
            assert [s["stage"] for s in door.store.stages("run-1")] == ["discovery", "judge", "build", "gate", "gate"], "only the gate runs again"


async def test_a_rehearsal_goes_on_from_what_an_earlier_one_paid_for(tmp_path):
    gate = FakeGate([("A member was charged twice.", True)], [("A member was charged twice.", True)])
    async with Workshop(tmp_path / "one", writes(2), writes(2), gate=gate) as shop:
        async with open_door(tmp_path / "one", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            await until_state(sim, "failed", "tool-library-build")
    async with Workshop(tmp_path / "two", writes(3)) as shop:
        async def pipeline(run: OrderRun) -> None:
            carry_over(run, tmp_path / "one", tmp_path / "two" / "repos")
            await shop.pipeline(run)

        async with open_door(tmp_path / "two", pipeline) as door, call_in(door) as sim:
            product = (await sim.call("submit_order", **shop.order(run_id="run-2")))["product_id"]
            await until_state(sim, "live", "tool-library-build")
            assert [s["stage"] for s in door.store.stages("run-2")] == ["build", "gate"], "the rules, the checks and the code were already paid for"
            assert not shop.mind.bodies and not shop.examiner.asked
            assert "A member was charged twice." in shop.stages.calls[0].prompt
            assert (await sim.call("deliver", **loan(product, 1, BEFORE)))["summary"] == "asks for $3 by rules 1"
