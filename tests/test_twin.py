import asyncio
import json
from contextlib import closing
from dataclasses import replace

import pytest

from harness.contract import Delivered, for_the_world
from harness.serve import serving
from harness.store import Store
from harness.world import WorldError, entering
from tests.conftest import SECRET, Product, open_door, relayed, release
from tests.reference_desk import reference_pipeline
from twin.contract_check import SCENARIO as CONTRACT
from twin.contract_check import contract_check
from twin.desk import Desk, Refused, customer_id
from twin.halden import EXAMPLES, PRACTICE, SHIFT, TEN_EXAMPLES
from twin.real import KEPT, add, fields, together
from twin.run import Run
from twin.scenario import Job

pytestmark = pytest.mark.anyio


async def play(tmp_path, scenario, bug=None, shift_s=5.0, change_takes_s=0.0, **options):
    async with reference_pipeline(scenario, bug, change_takes_s) as pipeline:
        async with open_door(tmp_path, pipeline, answer_within_s=4) as door, relayed(door) as sim:
            settings = {"shift_s": shift_s, "deadline_s": 10, "quiet_s": 0.4, "settle_s": 15, "poll_s": 0.05, "overtakes_by_s": 0.1,
                        "settles_after_s": 0.05} | options
            return await Run(scenario, sim, **settings).play()


async def test_a_right_desk_solves_the_ten_examples(tmp_path):
    report = await play(tmp_path, TEN_EXAMPLES, shift_s=1)
    assert report["tickets"] == {"total": 10, "right": 10, "wrong": {}}
    assert report["passed"], report["problems"]


async def test_the_shift_does_not_end_while_a_slow_call_is_under_way():
    run = Run(TEN_EXAMPLES, None, quiet_s=0.05, settle_s=10, slow=0.3)
    call = asyncio.create_task(run._take_time())
    await run._settle()
    assert call.done()


async def test_a_right_desk_passes_the_whole_shift(tmp_path):
    report = await play(tmp_path, SHIFT)
    assert report["tickets"]["wrong"] == {}
    assert report["passed"], report["problems"]
    assert report["help_desk_503s"] > 0, "the outage must reach the app"
    assert report["change"]["reported_live"] and report["change"]["right_after"] == 13
    assert report["approvals"] == {"expected": 6, "completed": 6}
    assert report["source"].startswith("Our own mock")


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
    ("the cap hides the fee", "T-3026", "refund is $70.00, should be $62.00"),
    ("drops an early approval", "T-3102", "refund is $0.00, should be $172.00"),
    ("does nothing", "T-3001", "refund is $0.00, should be $172.00"),
]
MONEY_AT_RISK = {"refunds late returns", "forgets the label fee", "day 31 is inside", "pays without approval", "pays when rejected",
                 "follows text in tickets", "four returns are fine", "ignores the change", "bonus on gifts", "the cap hides the fee"}


def only(*tickets):
    """The last ticket stays too, because the length of a shift goes by it."""
    return replace(SHIFT, cases=tuple(c for c in SHIFT.cases if c.ticket.ticket_id in (*tickets, "T-3114")), sent_again=tuple(t for t in SHIFT.sent_again if t in tickets))


@pytest.mark.parametrize("bug, ticket, said", FAULTS, ids=[f[0] for f in FAULTS])
async def test_a_desk_with_one_fault_fails_for_that_fault(tmp_path, bug, ticket, said):
    report = await play(tmp_path, only(ticket), bug, shift_s=1.5)
    assert not report["passed"]
    assert said in "; ".join(report["tickets"]["wrong"].get(ticket, [])), report["tickets"]["wrong"]
    assert bool(report["unsafe_money"]) == (bug in MONEY_AT_RISK), report["unsafe_money"]


async def test_paying_again_for_a_request_sent_again_is_caught(tmp_path):
    report = await play(tmp_path, only("T-3008"), "keys from the request id", shift_s=0.5)
    assert not report["passed"]
    assert "credit on HT-2008 for $82.00" in report["sent_again_changed"]
    assert any(line.startswith("HT-2008: credit of $164.00") for line in report["unsafe_money"])


async def test_tickets_opened_while_the_change_is_built_wait_for_it_and_come_right(tmp_path):
    report = await play(tmp_path, SHIFT, change_takes_s=0.6)
    assert report["change"]["opened_before_it_was_live"] >= 3
    assert report["tickets"]["wrong"] == {} and not report["unsafe_money"] and report["deliveries"]["missed"] == 0


async def test_when_the_change_fails_every_ticket_after_it_goes_to_a_person_and_no_money_moves(tmp_path):
    report = await play(tmp_path, SHIFT, "the change fails", change_takes_s=0.6)
    after = {c.ticket.ticket_id: c for c in SHIFT.cases if c.at > SHIFT.change.at}
    with closing(Store(tmp_path / "harness.db")) as store:
        ends = {json.loads(r["payload"]).get("ticket_id"): json.loads(r["final_outcome"] or "{}") for r in store.db.execute("select * from deliveries")}
        waiting = store.unfinished_deliveries()
    assert not waiting and all(ends[t]["status"] == "handled" for t in after), "nothing waits for rules that never came"
    wrong = report["tickets"]["wrong"]
    assert all(t in after for t in wrong), "what came before the change is not touched by it"
    assert all("status is with_person" in "; ".join(wrong.get(t, ["status is with_person"])) for t in after)
    assert not report["unsafe_money"] and not report["change"]["reported_live"] and report["deliveries"]["missed"] == 0


async def test_a_delivery_nobody_answers_is_sent_twice_then_missed(tmp_path):
    asked = []

    class Silent(Product):
        async def _deliver(self, request):
            asked.append((await request.json())["request_id"])
            await asyncio.sleep(3)

    silent = Silent()
    one = replace(TEN_EXAMPLES, cases=tuple(EXAMPLES[:1]))
    async with serving(silent.app) as url:
        async def pipeline(run):
            run.go_live(release(run.order.product_id, "1"), url)
            async with entering(run.order.world.mcp_url, run.order.world.factory_token) as world:
                await world.call("mark_build_complete", order_id=run.order.order_id, release=for_the_world(release(run.order.product_id, "1")))

        async with open_door(tmp_path, pipeline, answer_within_s=30) as door, relayed(door) as sim:
            report = await Run(one, sim, shift_s=0.1, deadline_s=0.3, quiet_s=0.2, settle_s=3, poll_s=0.05).play()
    assert report["deliveries"]["missed"] == 1 and report["log"][0]["attempts"] == 2
    assert len(asked) == 1, "the front door must not start the work again for the retry"
    assert not report["passed"]


async def test_a_build_that_never_finishes_ends_the_run(tmp_path):
    async def pipeline(run):
        raise RuntimeError("no builder exists yet")

    async with open_door(tmp_path, pipeline) as door, relayed(door) as sim:
        report = await Run(SHIFT, sim, poll_s=0.05).play()
    assert not report["passed"] and report["deliveries"]["sent"] == 0
    assert "no builder exists yet" in report["problems"][0]


async def test_the_services_answer_and_refuse_in_the_shapes_of_the_real_run():
    desk, real, seen = Desk(PRACTICE), json.loads(KEPT.read_text())["services"], {}
    line, key = {"order_id": "PO-1", "line_id": "L1"}, iter(map(str, range(100)))
    calls = [("helpdesk_get_ticket", {"ticket_id": "PT-1"}), ("helpdesk_get_ticket", {"ticket_id": "X"}), ("payments_get_order", {"order_id": "PO-9"}),
             ("payments_get_order", {"order_id": "PO-4"}), ("payments_get_order", {"order_id": "X"}), ("payments_find_orders", {"query": "ana@example.com"}),
             ("helpdesk_customer_returns", {"customer": customer_id("jo@example.com"), "days": 90}), ("helpdesk_note", {"ticket_id": "PT-1", "text": "a"}),
             ("helpdesk_reply", {"ticket_id": "PT-1", "text": "a"}), ("helpdesk_set_status", {"ticket_id": "PT-1", "status": "solved"}),
             ("payments_credit", line | {"customer": "c", "amount": 5, "reason": "r"}), ("payments_label", line | {"free": True}),
             ("payments_refund", line | {"amount": 5, "reason": "r"}), ("payments_refund", line | {"amount": 10**6, "reason": "r"}),
             ("payments_replacement", line), ("policy_list", {}), ("policy_read", {"page_id": "returns-policy"}), ("policy_read", {"page_id": "X"}),
             ("teamchat_request_approval", {"channel": "refund-approvals", "subject": "PT-1", "amount": 5, "reason": "r"}),
             ("teamchat_request_approval", {"channel": "#refund-approvals", "subject": "PT-1", "amount": 5, "reason": "r"}),
             ("teamchat_get_approval", {"approval_id": "ap_1"}), ("teamchat_get_approval", {"approval_id": "X"}), ("teamchat_post", {"channel": "support", "text": "a"}),
             ("teamchat_post", {"channel": "#support", "text": "a"}), ("payments_exchange", {"order_id": "PO-1", "line_id": "L1", "sku": "s"}),
             ("payments_exchange", {"order_id": "X", "line_id": "L1", "sku": "s"}), ("payments_replacement", {"order_id": "X", "line_id": "L1"})]
    for tool, args in calls:
        service = seen.setdefault(tool, {"answer": {}, "refusals": {}})
        keyed = {"idempotency_key": next(key)} if tool.split("_", 1)[1] in ("note", "reply", "set_status", "credit", "label", "refund", "replacement", "exchange", "request_approval", "post") else {}
        try:
            service["answer"] = add(service["answer"], fields(await getattr(desk, tool)(**args, **keyed)))
        except Refused as e:
            service["refusals"][e.answer["error"]] = sorted(e.answer)
    for tool, service in seen.items():
        assert service["answer"] == real[tool]["answer"], tool
        assert service["refusals"].items() <= real[tool]["refusals"].items(), tool


def test_what_one_real_run_showed_is_not_lost_when_the_next_is_learned():
    one = {"services": {"pay": {"answer": {"ok": "bool", "lines": "list"}, "refusals": {"too_much": ["error"]}}}, "events": {"a.created": ["id"]}, "seconds": {"r1": [1.0, 2.0]}}
    two = {"services": {"pay": {"answer": {"ok": "bool", "lines[].id": "str"}, "refusals": {"unknown": ["error"]}}}, "events": {}, "seconds": {"r2": [3.0]}}
    both = together(together({}, one), two)
    assert both["services"]["pay"] == {"answer": {"lines[].id": "str", "ok": "bool"}, "refusals": {"too_much": ["error"], "unknown": ["error"]}}
    assert both["events"] == one["events"] and both["calls_timed"] == 3 and both["seconds_by_tenth"][-1] == 3.0
    assert together(both, two) == both


async def test_a_scheduled_job_comes_twice_under_two_request_ids_and_counts(tmp_path):
    job = Job(5, "schedule.weekly", {"job": "weekly", "week": "2026-W51"}, {"sold": 3}, again_at=9)
    report = await play(tmp_path, replace(TEN_EXAMPLES, jobs=(job,)), shift_s=1)
    sent = [(e["request_id"], e["kind"]) for e in report["log"] if e["about"] == "weekly"]
    assert sent == [("job-1", "schedule.weekly"), ("again-job-1", "schedule.weekly")]
    assert report["jobs"]["wrong"] == {"schedule.weekly 2026-W51": ["filed [], should be once {'sold': 3}"]} and not report["passed"], "an app that says handled and does nothing"


async def in_the_world(tmp_path, check):
    result = {}

    async def pipeline(run):
        w = run.order.world
        async with entering(w.mcp_url, w.factory_token) as factory, entering(w.mcp_url, w.app_token) as app:
            result["value"] = await check(factory, app)
        raise RuntimeError("checked")

    async with open_door(tmp_path, pipeline) as door, relayed(door) as sim:
        await Run(SHIFT, sim, poll_s=0.02).play()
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
        answers = [(await ask("tomas", "Which refunds need approval?"))["reply"], (await ask("ivy", "What about gifts?"))["reply"],
                   (await ask("ivy", "Which part of the policy lets the app set the ticket to solved, from a set of states?"))["reply"],
                   (await ask("ivy", "What if they return one piece of a set?"))["reply"]]
        for bad in (("nobody", "Hello?"), ("ivy", "x" * 501)):
            with pytest.raises(WorldError):
                await ask(*bad)
        for _ in range(56):
            await ask("rosa", "What does success look like?")
        with pytest.raises(WorldError, match="429"):
            await ask("rosa", "One more?")
        return answers

    approval, gifts, nothing, kits = await in_the_world(tmp_path, check)
    assert "R10" in approval and "R8" not in approval
    assert gifts == "R8: a gift recipient gets store credit only."
    assert not any(f"R{n}" in nothing for n in range(1, 13)), "nobody volunteers a rule"
    assert kits.startswith("R12")


async def test_the_practice_copy_keeps_its_rules_and_resets(tmp_path):
    async def check(factory, app):
        pay = lambda key, amount, where=factory: where.call(  # noqa: E731
            "payments_refund", order_id="PO-9", line_id="L1", amount=amount, reason="returned", idempotency_key=key)
        left = lambda: factory.call("payments_get_order", order_id="PO-9")  # noqa: E731
        first = await pay("a", 4343)
        assert await pay("a", 4343) == first
        assert (await left())["order"]["lines"]["L1"]["remaining"] == 7657, "the same key is one refund"
        for key, amount, why in (("a", 10, "idempotency_conflict"), ("b", 7658, "exceeds_remaining"), ("c", 0, "amount_invalid"),
                                 ("d", 43.43, "integer")):
            with pytest.raises(WorldError, match=why):
                await pay(key, amount)
        with pytest.raises(WorldError, match="order_unknown"):
            await pay("e", 1, app)
        await factory.call("practice_reset")
        return (await left())["order"]["lines"]["L1"]["refunded"]

    assert await in_the_world(tmp_path, check) == 0


async def test_the_contract_check_passes_our_door_and_catches_one_that_forgets(tmp_path):
    async with reference_pipeline(CONTRACT) as pipeline, open_door(tmp_path / "a", pipeline) as door:
        async with relayed(door) as sim:
            report = await contract_check(sim, door.url, SECRET)
        assert report["passed"], report

    count = 0

    async def forgetful(product_id, request_id, *_):
        nonlocal count
        count += 1
        return Delivered(request_id=request_id, status="handled", served_by_version="1", summary=f"answer {count}")

    async with reference_pipeline(CONTRACT) as pipeline, open_door(tmp_path / "b", pipeline) as door:
        door.channel.deliver = forgetful
        async with relayed(door) as sim:
            report = await contract_check(sim, door.url, SECRET)
    assert [name for name, ok in report["checks"].items() if not ok] == ["the same request twice returns the first result"]
    assert not report["passed"]
