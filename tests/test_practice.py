import json
from contextlib import asynccontextmanager
from pathlib import Path

import pytest

from harness.contract import World as WorldAccess
from harness.discovery import FACTORY_ONLY
from harness.models import GLM, Upstream
from harness.mold import Answered, Mold
from harness.orders import OrderRun
from harness.practice import Practice, Sample, chosen, fields_never_seen, other_spellings, read_what_needs_no_id, words_never_seen, words_seen
from harness.products import prepare_product_repo
from harness.serve import serving
from harness.store import Caps, Store
from harness.world import entering
from tests.conftest import NOW
from tests.fake_models import FakeMind
from twin.desk import Desk
from twin.halden import PRACTICE, TEN_EXAMPLES
from twin.server import World

pytestmark = pytest.mark.anyio
PRICES = Path(__file__).resolve().parent.parent / "router" / "prices.json"
FACTORY, APP = "factory-token-36", "app-token-36"
MOLD = Mold(product_id="p-1", client_name="Halden Trail", version=1, order_id="o-1", purpose="Handle returns.", statements=[], services=[], unused=[])


def tries(*calls, enough=False):
    return {"calls": [{"tool": t, "args_json": json.dumps(a) if isinstance(a, dict) else a} for t, a in calls], "enough": enough}


READS = tries(("payments_get_order", {"order_id": "PO-7"}), ("payments_get_order", {"order_id": "PO-5"}))
WRITES = tries(("payments_refund", {"order_id": "PO-2", "line_id": "L1", "amount": 100, "reason": "r"}),
               ("mark_build_complete", {"order_id": "o-1", "release": {"version": "1"}}), ("payments_get_order", "{not json"))


class Tried:
    def __init__(self, world, desk, mind, store, practice, run):
        self.world, self.desk, self.mind, self.store, self.practice, self.run = world, desk, mind, store, practice, run

    async def services(self):
        async with entering(self.run.order.world.mcp_url, FACTORY) as world:
            return [t for t in await world.tools() if t["name"] not in FACTORY_ONLY]

    async def samples(self):
        return await self.practice.run(self.run, mold=MOLD, services=await self.services())


@asynccontextmanager
async def trying(tmp_path, replies, told="Approvals are asked in #refund-approvals, the practice channel. We are friendly.", **options):
    live, desk = Desk(PRACTICE), Desk(PRACTICE, fail_every=3)
    world, mind, store = World(TEN_EXAMPLES, live, desk, FACTORY, APP), FakeMind({"Tries": replies}), Store(tmp_path / "h.db")
    async with serving(world.app) as url, serving(mind.app) as mind_url:
        store.add_order(run_id="r", order_id="o-1", kind="new_product", product_id="p-1", client_name="Halden Trail", request_text="Returns.",
                        virtual_now=NOW, model_gateway=None, world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=FACTORY, app_token=APP))
        run = OrderRun(store.order("r", "o-1"), store, Caps())
        run.keep_answer(Answered(1, "sam", "Which records?", "w", told))
        practice = Practice(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES, keep=tmp_path / "c", stop_file=tmp_path / "STOP", models=(GLM,),
                            pause_s=0.01, **options)
        try:
            yield Tried(world, desk, mind, store, practice, run)
        finally:
            assert live.calls == 0, "only the practice copy may be touched"
            store.close()


async def test_lists_and_the_pages_they_name_are_read_without_a_model(tmp_path):
    async with trying(tmp_path, [tries(enough=True)]) as t:
        async with entering(t.run.order.world.mcp_url, FACTORY) as world:
            samples = await read_what_needs_no_id(world, await t.services())
    assert [(s.tool, s.args) for s in samples] == [("policy_list", {}), ("policy_read", {"page_id": "returns-policy"})]
    assert "R12:" in samples[1].output["page"]["text"] and t.mind.bodies == []


async def test_every_service_is_tried_without_a_model_and_all_is_put_back(tmp_path):
    async with trying(tmp_path, [READS, WRITES, tries(enough=True)]) as t:
        samples = await t.samples()
        by_tool = {}
        for s in samples:
            by_tool.setdefault(s.tool, []).append(s)
        assert "17 of 17 services answered." in t.store.stages("r")[0]["note"]
        assert by_tool["payments_refund"][0].output | {"refund_id": ""} == {"ok": True, "refund_id": "", "remaining": 17999, "status": "pending"}
        assert [s.error for s in by_tool["payments_refund"][1:]] == ["payments_refund: exceeds_remaining, remaining: 17999", ""]
        assert by_tool["teamchat_get_approval"][0].output["approval"]["status"] == "pending", "an answer gives what the next call needs"
        assert "order_unknown" in by_tool["payments_get_order"][-3].error
        assert not t.world.built.is_set() and "mark_build_complete" not in by_tool, "only the client's own services"
        assert t.desk.effects == [] and t.desk.orders["PO-1"].lines[0].refunded_cents == 0
        assert all("idempotency_key" not in s.args for s in samples)
        first, second, _ = t.mind.prompts("Tries")
        assert "#refund-approvals" in first and "Every tool has answered once." in first and '"paid": 9000' in second
        assert await t.samples() == samples and len(t.mind.bodies) == 3, "a restart uses what was kept"


async def test_a_model_is_not_done_while_a_service_has_never_answered(tmp_path):
    ask = ("teamchat_request_approval", {"channel": "refund-approvals", "subject": "E2", "amount": 5, "reason": "r"})
    async with trying(tmp_path, [tries(enough=True), tries(ask), tries(enough=True)], told="Nobody said where.") as t:
        await t.samples()
        first, second, *_ = t.mind.prompts("Tries")
        assert "No successful answer yet from: teamchat_request_approval, teamchat_get_approval, teamchat_post." in first
        assert "You sent no new call although some tools have never answered." in second
        assert "17 of 17 services answered." in t.store.stages("r")[0]["note"], "what the model found lets the code call the rest"
        assert len(t.mind.bodies) == 3, "it is told only once"


async def test_a_name_refused_with_its_mark_is_tried_without_it(tmp_path):
    ask = ("teamchat_request_approval", {"channel": "#refund-approvals", "subject": "E2", "amount": 5, "reason": "r"})
    nowhere = ("teamchat_post", {"channel": "#nowhere", "text": "hi"})
    async with trying(tmp_path, [tries(ask, nowhere)], told="Nobody said where.") as t:
        samples = [s for s in await t.samples() if s.tool.startswith("teamchat")]
    assert [(c, bool(s.error)) for s in samples if (c := s.args.get("channel")) not in (None, "email", "practice")][:4] == [("#refund-approvals", True), ("refund-approvals", False), ("#nowhere", True), ("nowhere", True)]
    assert other_spellings(samples) == {("teamchat_request_approval", "channel", "#refund-approvals"): "refund-approvals"}


async def test_a_service_that_is_down_for_a_moment_is_no_refusal(tmp_path):
    async with trying(tmp_path, [tries(*(("helpdesk_get_ticket", {"ticket_id": f"PT-{n}"}) for n in range(1, 8)))]) as t:
        assert {s.error for s in await t.samples() if s.tool == "helpdesk_get_ticket"} == {"", "helpdesk_get_ticket: ticket_unknown"}


async def test_a_model_that_fails_leaves_what_was_found(tmp_path):
    async with trying(tmp_path, ["not json"]) as t:
        assert "payments_refund" in [s.tool for s in await t.samples()]
        stage, = t.store.stages("r")
        assert stage["outcome"] == "passed" and "It ended early" in stage["note"]


async def test_it_stops_when_nothing_new_is_asked_and_never_passes_its_share(tmp_path):
    async with trying(tmp_path, [READS]) as t:
        await t.samples()
        assert len(t.mind.bodies) == 2
    async with trying(tmp_path / "poor", [READS], most_usd=0.001) as t:
        await t.samples()
        assert t.mind.bodies == [] and "too little" in t.store.stages("r")[0]["note"]


async def test_a_person_can_stop_it(tmp_path):
    (tmp_path / "STOP").touch()
    async with trying(tmp_path, [READS]) as t:
        await t.samples()
        assert t.mind.bodies == [] and "stopped by a person" in t.store.stages("r")[0]["note"]


def test_the_builder_finds_the_answers_in_its_repository(tmp_path):
    prepare_product_repo(tmp_path / "repo", mold=MOLD, services=[], samples=[Sample(tool="t", args={"id": "A"}, output={"a": 1})] * 2)
    assert json.loads((tmp_path / "repo" / "samples.json").read_text()) == [{"tool": "t", "args": {"id": "A"}, "output": {"a": 1}}]


async def test_a_field_that_is_empty_in_every_answer_is_looked_for_in_the_records_beside(tmp_path):
    async with trying(tmp_path, [tries(enough=True)]) as t:
        orders = {s.args["order_id"]: s.output for s in chosen(await t.samples()) if s.tool == "payments_get_order" and not s.error}
        assert orders["PO-1"]["order"]["lines"]["L1"]["parts"] == []
        assert orders["PO-9"]["order"]["lines"]["L1"]["parts"][0] == {"part_id": "pot", "name": "Pot", "list_price": 8000}


def test_the_builder_gets_each_shape_and_each_refusal_once():
    def s(output=None, error=""):
        return Sample(tool="t", args={}, output=output, error=error)

    rows = [s({"a": 1, "b": None}), s({"a": 2, "b": None}), s({"a": 1, "b": {"c": 1}}), s(error="unknown: A-1"), s(error="unknown: B-22"), s(error="too_much: 5")]
    assert chosen(rows) == [rows[0], rows[2], rows[3], rows[5]]


def test_a_word_for_a_state_reaches_the_builder_though_the_answer_looks_like_another():
    def s(state, **more):
        return Sample(tool="t", args={"id": "open"}, output={"ref": "A-1", "state": state, "who": "Ana Li", "items": [{"type": "plain"}]} | more)

    rows = [s("planned"), s("planned"), s("cancelled_by_carrier"), s("open")]
    assert chosen(rows) == [rows[0], rows[2]], "a word that we sent ourselves is not news"
    assert words_seen(rows) == {"t": {"state": ["planned", "cancelled_by_carrier"], "items[].type": ["plain"]}}
    assert words_never_seen("t", {"state": "cancelled", "items": [{"type": "plain"}]}, words_seen(rows)) == ["state is 'cancelled', seen: planned, cancelled_by_carrier"]


async def test_every_record_that_the_people_named_is_read_without_a_model(tmp_path):
    async with trying(tmp_path, [tries(enough=True)], told="Orders PO-2 to PO-5 are for practice, and so is message PT-3. Approvals are asked in #refund-approvals.", most_usd=0.0) as t:
        read = [(s.tool, *s.args.values()) for s in await t.samples() if not s.error]
        assert t.mind.bodies == [] and "17 of 17 services answered." in t.store.stages("r")[0]["note"], "the code goes on when the model has no money"
    assert {("payments_get_order", f"PO-{n}") for n in (2, 3, 4, 5)} <= {*read} and ("helpdesk_get_ticket", "PT-3") in read


def test_a_made_up_field_is_found_wherever_it_is():
    seen = [Sample(tool="t", args={}, output={"a": 1, "more": None, "lines": [{"x": 1, "kit": []}]}), Sample(tool="t", args={}, error="no")]
    assert fields_never_seen("t", {"a": 5, "lines": [{"x": 2, "kit": [{"n": 1}]}], "more": {"any": 1}}, seen) == []
    assert fields_never_seen("t", {"A": 5, "lines": [{"y": 2}]}, seen) == ["A", "lines[].y"]
    assert fields_never_seen("other", {"z": 1}, seen) == []
