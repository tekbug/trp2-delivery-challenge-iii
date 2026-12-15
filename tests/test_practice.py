import json
from contextlib import asynccontextmanager
from pathlib import Path

import pytest

from harness.contract import World as WorldAccess
from harness.discovery import FACTORY_ONLY
from harness.models import GLM, Upstream
from harness.mold import Answered, Mold
from harness.orders import OrderRun
from harness.practice import Practice, Sample, chosen, fields_never_seen, other_spellings, read_what_needs_no_id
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


READS = tries(("helpdesk_get_ticket", {"ticket_id": "T-E1"}), ("payments_get_order", {"order_id": "HT-101"}), ("payments_get_order", {"order_id": "HT-109"}))
WRITES = tries(("payments_refund", {"order_id": "HT-101", "line_id": "L1", "amount": 100, "reason": "r"}),
               ("payments_refund", {"order_id": "HT-101", "line_id": "L1", "amount": 10**6, "reason": "r"}),
               ("teamchat_request_approval", {"channel": "refund-approvals", "subject": "E2", "amount": 5, "reason": "r"}),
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
async def trying(tmp_path, replies, **options):
    live, desk = Desk(PRACTICE), Desk(PRACTICE, fail_every=3)
    world, mind, store = World(TEN_EXAMPLES, live, desk, FACTORY, APP), FakeMind({"Tries": replies}), Store(tmp_path / "h.db")
    async with serving(world.app) as url, serving(mind.app) as mind_url:
        store.add_order(run_id="r", order_id="o-1", kind="new_product", product_id="p-1", client_name="Halden Trail", request_text="Returns.",
                        virtual_now=NOW, model_gateway=None, world=WorldAccess(mcp_url=f"{url}/mcp", factory_token=FACTORY, app_token=APP))
        run = OrderRun(store.order("r", "o-1"), store, Caps())
        run.keep_answer(Answered(1, "sam", "Which records?", "w", "Try ticket T-E1 and order HT-101. We are friendly."))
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
    assert "R12:" in samples[1].output["text"] and t.mind.bodies == []


async def test_the_services_are_tried_and_put_back(tmp_path):
    async with trying(tmp_path, [READS, WRITES, tries(enough=True)]) as t:
        samples = await t.samples()
        by_tool = {}
        for s in samples:
            by_tool.setdefault(s.tool, []).append(s)
        assert by_tool["helpdesk_get_ticket"][0].output["text"].startswith("Hi, the rain jacket"), "a 503 is tried again"
        assert by_tool["payments_get_order"][1].output["lines"][0]["kit_parts"][0] == {"name": "Pot", "list_price": 8000}
        assert by_tool["payments_refund"][0].output["amount"] == 100 and "exceeds_remaining" in by_tool["payments_refund"][1].error
        assert by_tool["teamchat_request_approval"][0].output["approval_id"] == "apr_001"
        assert not t.world.built.is_set() and "mark_build_complete" not in by_tool, "only the client's own services"
        assert t.desk.effects == [] and t.desk.orders["HT-101"].lines[0].refunded_cents == 0
        assert all("idempotency_key" not in s.args for s in samples)

        stage, = t.store.stages("r")
        assert stage["stage"] == "practice" and stage["outcome"] == "passed" and "Never seen: helpdesk_reply" in stage["note"]
        first, second, _ = t.mind.prompts("Tries")
        assert "order HT-101" in first and "friendly" not in first, "only what names something is worth its tokens"
        assert "No successful answer yet from: helpdesk_get_ticket" in first and '"paid": 18000' in second
        assert await t.samples() == samples and len(t.mind.bodies) == 3, "a restart uses what was kept"


async def test_a_name_refused_with_its_mark_is_tried_without_it(tmp_path):
    ask = ("teamchat_request_approval", {"channel": "#refund-approvals", "subject": "E2", "amount": 5, "reason": "r"})
    nowhere = ("teamchat_post", {"channel": "#nowhere", "text": "hi"})
    async with trying(tmp_path, [tries(ask, nowhere)]) as t:
        samples = [s for s in await t.samples() if s.tool.startswith("teamchat")]
    assert [(s.args["channel"], bool(s.error)) for s in samples] == [("#refund-approvals", True), ("refund-approvals", False), ("#nowhere", True), ("nowhere", True)]
    assert other_spellings(samples) == {("teamchat_request_approval", "channel", "#refund-approvals"): "refund-approvals"}


async def test_a_service_that_is_down_for_a_moment_is_no_refusal(tmp_path):
    async with trying(tmp_path, [tries(*(("helpdesk_get_ticket", {"ticket_id": f"T-E{n}"}) for n in range(1, 8)))]) as t:
        samples = await t.samples()
        assert [s.error for s in samples if s.tool == "helpdesk_get_ticket"] == [""] * 7


async def test_a_model_that_fails_leaves_what_was_found(tmp_path):
    async with trying(tmp_path, ["not json"]) as t:
        samples = await t.samples()
        assert [s.tool for s in samples] == ["policy_list", "policy_read"]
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
    async with trying(tmp_path, [READS, tries(enough=True)]) as t:
        orders = [s for s in chosen(await t.samples()) if s.tool == "payments_get_order"]
        assert [s.args["order_id"] for s in orders] == ["HT-101", "HT-109", "HT-104"], "the first two have no shipping"
        assert orders[2].output["shipping"] == {"line_id": "shipping", "paid": 695, "refunded": 0, "remaining": 695}


def test_the_builder_gets_each_shape_and_each_refusal_once():
    def s(output=None, error=""):
        return Sample(tool="t", args={}, output=output, error=error)

    rows = [s({"a": 1, "b": None}), s({"a": 2, "b": None}), s({"a": 1, "b": {"c": 1}}), s(error="unknown: A-1"), s(error="unknown: B-22"), s(error="too_much: 5")]
    assert chosen(rows) == [rows[0], rows[2], rows[3], rows[5]]


def test_a_made_up_field_is_found_wherever_it_is():
    seen = [Sample(tool="t", args={}, output={"a": 1, "more": None, "lines": [{"x": 1, "kit": []}]}), Sample(tool="t", args={}, error="no")]
    assert fields_never_seen("t", {"a": 5, "lines": [{"x": 2, "kit": [{"n": 1}]}], "more": {"any": 1}}, seen) == []
    assert fields_never_seen("t", {"A": 5, "lines": [{"y": 2}]}, seen) == ["A", "lines[].y"]
    assert fields_never_seen("other", {"z": 1}, seen) == []
