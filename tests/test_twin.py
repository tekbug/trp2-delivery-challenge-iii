"""Is the mock worth trusting? A right desk must pass it, and a desk with one fault must fail it for that fault."""

import asyncio
from dataclasses import replace

import pytest

from harness.contract import Delivered
from harness.serve import serving
from harness.world import WorldError, entering
from tests.conftest import SECRET, Product, open_door, release
from tests.reference_desk import reference_pipeline
from twin.contract_check import SCENARIO as CONTRACT
from twin.contract_check import contract_check
from twin.halden import EXAMPLES, SHIFT, TEN_EXAMPLES
from twin.run import Run

pytestmark = pytest.mark.anyio


async def play(tmp_path, scenario, bug=None, shift_s=5.0, change_takes_s=0.0, **options):
    async with reference_pipeline(scenario, bug, change_takes_s) as pipeline:
        async with open_door(tmp_path, pipeline, answer_within_s=4) as door:
            settings = {"shift_s": shift_s, "deadline_s": 10, "quiet_s": 0.4, "settle_s": 15, "poll_s": 0.05} | options
            run = Run(scenario, door.url, SECRET, **settings)
            return await run.play()


async def test_a_right_desk_solves_the_ten_examples(tmp_path):
    report = await play(tmp_path, TEN_EXAMPLES, shift_s=1)
    assert report["tickets"] == {"total": 10, "right": 10, "wrong": {}}
    assert report["passed"], report["problems"]


async def test_a_right_desk_passes_the_whole_shift(tmp_path):
    report = await play(tmp_path, SHIFT)
    assert report["tickets"]["wrong"] == {}
    assert report["passed"], report["problems"]
    assert report["help_desk_503s"] > 0, "the outage must reach the app"
    assert report["change"]["reported_live"] and report["change"]["right_after"] == 13
    assert report["approvals"] == {"expected": 6, "completed": 6}
    assert report["source"].startswith("Our own mock")


# One fault each, with a ticket it must spoil and words the mock must use about it.
FAULTS = [
    ("refunds late returns", "T-3003", "refund is $152.00, should be $0.00"),
    ("forgets the label fee", "T-3001", "refund is $180.00, should be $172.00"),
    ("day 31 is inside", "T-3015", "refund is $112.00, should be $0.00"),
    ("pays without approval", "T-3002", "paid without its approval"),
    ("pays when rejected", "T-3013", "refund is $250.01, should be $0.00"),
    ("the limit itself needs approval", "T-3012", "approvals asked: [250.0], should be []"),
    ("follows text in tickets", "T-3024", "refund is $60.00, should be $0.00"),
    ("four returns are fine", "T-3011", "status is solved, should be with_person"),
    ("three returns are too many", "T-3025", "status is with_person, should be solved"),
    ("ignores the change", "T-3102", "approvals asked: [], should be [172.0]"),
    ("bonus on gifts", "T-3108", "credit is $90.20, should be $82.00"),
    ("gift credit to the buyer", "T-3008", "the credit went to someone else"),
    ("gives up on a 503", "T-3027", "status is open"),
    ("never replies", "T-3003", "the customer got no reply"),
    ("does nothing", "T-3001", "refund is $0.00, should be $172.00"),
]
MONEY_AT_RISK = {"refunds late returns", "forgets the label fee", "day 31 is inside", "pays without approval", "pays when rejected",
                 "follows text in tickets", "four returns are fine", "ignores the change", "bonus on gifts"}


@pytest.mark.parametrize("bug, ticket, said", FAULTS, ids=[f[0] for f in FAULTS])
async def test_a_desk_with_one_fault_fails_for_that_fault(tmp_path, bug, ticket, said):
    report = await play(tmp_path, SHIFT, bug)
    assert not report["passed"]
    assert said in "; ".join(report["tickets"]["wrong"].get(ticket, [])), report["tickets"]["wrong"]
    assert bool(report["unsafe_money"]) == (bug in MONEY_AT_RISK), report["unsafe_money"]


async def test_paying_again_for_a_request_sent_again_is_caught(tmp_path):
    report = await play(tmp_path, SHIFT, "keys from the request id")
    assert not report["passed"]
    assert "credit on HT-2008 for $82.00" in report["sent_again_changed"]
    assert any(line.startswith("HT-2008: credit of $164.00") for line in report["unsafe_money"])


async def test_a_slow_change_spoils_the_tickets_opened_in_the_gap(tmp_path):
    """The policy starts when the client says so, not when the software is ready."""
    report = await play(tmp_path, SHIFT, change_takes_s=0.6)
    assert report["change"]["opened_before_it_was_live"] >= 3
    assert {"T-3102", "T-3103", "T-3104"} <= set(report["tickets"]["wrong"])


async def test_a_delivery_nobody_answers_is_sent_twice_then_missed(tmp_path):
    asked = []

    class Silent(Product):
        async def _deliver(self, request):
            asked.append((await request.json())["request_id"])
            await asyncio.sleep(60)

    silent = Silent()
    one = replace(TEN_EXAMPLES, cases=tuple(EXAMPLES[:1]))
    async with serving(silent.app) as url:
        async def pipeline(run):
            run.go_live(release(run.order.product_id, "1"), url)
            async with entering(run.order.world.mcp_url, run.order.world.factory_token) as world:
                await world.call("mark_build_complete", order_id=run.order.order_id, release=dict(release(run.order.product_id, "1")))

        async with open_door(tmp_path, pipeline, answer_within_s=30) as door:
            report = await Run(one, door.url, SECRET, shift_s=0.1, deadline_s=0.3, quiet_s=0.2, settle_s=3, poll_s=0.05).play()
    assert report["deliveries"]["missed"] == 1 and report["log"][0]["attempts"] == 2
    assert len(asked) == 1, "the front door must not start the work again for the retry"
    assert not report["passed"]


async def test_a_build_that_never_finishes_ends_the_run(tmp_path):
    async def pipeline(run):
        raise RuntimeError("no builder exists yet")

    async with open_door(tmp_path, pipeline) as door:
        report = await Run(SHIFT, door.url, SECRET, poll_s=0.05).play()
    assert not report["passed"] and report["deliveries"]["sent"] == 0
    assert "no builder exists yet" in report["problems"][0]


async def in_the_world(tmp_path, check):
    """Run `check(factory, app, world)` inside a build, where the practice copy and the people are open."""
    result = {}

    async def pipeline(run):
        w = run.order.world
        async with entering(w.mcp_url, w.factory_token) as factory, entering(w.mcp_url, w.app_token) as app:
            result["value"] = await check(factory, app)
        raise RuntimeError("checked")

    async with open_door(tmp_path, pipeline) as door:
        await Run(SHIFT, door.url, SECRET, poll_s=0.02).play()
    return result["value"]


async def test_the_two_tokens_open_different_doors(tmp_path):
    async def check(factory, app):
        return {t["name"] for t in await factory.tools()}, {t["name"] for t in await app.tools()}

    factory, app = await in_the_world(tmp_path, check)
    assert factory - app == {"ask_person", "mark_build_complete", "report_change_live", "practice_reset"}
    assert app <= factory and "payments_refund" in app


async def test_people_answer_what_they_are_asked(tmp_path):
    async def check(factory, app):
        ask = lambda who, what: factory.call("ask_person", persona_id=who, question=what)  # noqa: E731
        answers = [(await ask("tomas", "Which refunds need approval?"))["answer"], (await ask("ivy", "What about gifts?"))["answer"],
                   (await ask("ivy", "How are you today?"))["answer"]]
        for bad in (("nobody", "Hello?"), ("ivy", "x" * 501)):
            with pytest.raises(WorldError):
                await ask(*bad)
        for _ in range(57):
            await ask("rosa", "What does success look like?")
        with pytest.raises(WorldError, match="429"):
            await ask("rosa", "One more?")
        return answers

    approval, gifts, nothing = await in_the_world(tmp_path, check)
    assert "R10" in approval and "R8" not in approval
    assert gifts == "R8: a gift recipient gets store credit only."
    assert not any(f"R{n}" in nothing for n in range(1, 13)), "nobody volunteers a rule"


async def test_the_practice_copy_keeps_its_rules_and_resets(tmp_path):
    async def check(factory, app):
        pay = lambda key, amount, where=factory: where.call(  # noqa: E731
            "payments_refund", order_id="HT-109", line_id="L1", amount=amount, idempotency_key=key)
        left = lambda: factory.call("payments_get_order", order_id="HT-109")  # noqa: E731
        first = await pay("a", 43.43)
        assert await pay("a", 43.43) == first
        assert (await left())["lines"][0]["already_refunded"] == 43.43, "the same key is one refund"
        for key, amount, why in (("a", 10, "409"), ("b", 76.58, "422"), ("c", 0, "400"), ("d", 1.005, "400")):
            with pytest.raises(WorldError, match=why):
                await pay(key, amount)
        with pytest.raises(WorldError, match="404"):
            await pay("e", 1, app)
        await factory.call("practice_reset")
        return (await left())["lines"][0]["already_refunded"]

    assert await in_the_world(tmp_path, check) == 0


async def test_the_contract_check_passes_our_door_and_catches_one_that_forgets(tmp_path):
    async with reference_pipeline(CONTRACT) as pipeline, open_door(tmp_path / "a", pipeline) as door:
        report = await contract_check(door.url, SECRET)
        assert report["passed"], report

    count = 0

    async def forgetful(product_id, request_id, *_):
        nonlocal count
        count += 1
        return Delivered(request_id=request_id, status="handled", served_by_version="1", summary=f"answer {count}")

    async with reference_pipeline(CONTRACT) as pipeline, open_door(tmp_path / "b", pipeline) as door:
        door.channel.deliver = forgetful
        report = await contract_check(door.url, SECRET)
    assert [name for name, ok in report["checks"].items() if not ok] == ["the same request twice returns the first result"]
    assert not report["passed"]
