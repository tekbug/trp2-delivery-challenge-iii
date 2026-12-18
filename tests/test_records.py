import asyncio
import json
import re
from pathlib import Path

import pytest

from harness.serve import serving
from harness.store import Caps, Store
from tests.conftest import SECRET, WORLD, Product, call_in, live_product, open_door, order, releasing, until_state
from twin.fernhall import FERNHALL
from twin.ferry import FERRY
from twin.halden import PEOPLE, SHIFT

pytestmark = pytest.mark.anyio
ROOT = Path(__file__).resolve().parent.parent


def stages_then(*stages, then=None):
    started = []

    async def pipeline(run):
        for name, most, cost in stages:
            with run.stage(name, harness="pi", model="small", most_usd=most) as work:
                started.append(name)
                work.cost_usd, work.tokens_in, work.tokens_out = cost, 100, 10
        raise RuntimeError("all stages ran")

    pipeline.started = started
    return pipeline


async def note_of_failed_order(tmp_path, pipeline, **door_options):
    async with open_door(tmp_path, pipeline, **door_options) as door, call_in(door) as sim:
        await sim.call("submit_order", **order())
        return (await until_state(sim, "failed"))["note"], door.store.stages("run-1")


async def test_an_order_stops_before_it_could_pass_one_dollar(tmp_path):
    pipeline = stages_then(("plan", 0.30, 0.10), ("implement", 0.60, 0.55), ("evaluate", 0.40, 0.01))
    note, stages = await note_of_failed_order(tmp_path, pipeline)
    assert note == "OverBudget: evaluate may cost $0.40 and $0.35 of this order's $1.00 is left"
    assert pipeline.started == ["plan", "implement"], "the third stage must never start"
    assert [(s["stage"], s["cost_usd"], s["outcome"]) for s in stages] == [("plan", 0.1, "passed"), ("implement", 0.55, "passed")]


async def test_exactly_one_dollar_is_allowed(tmp_path):
    note, _ = await note_of_failed_order(tmp_path, stages_then(("a", 0.7, 0.7), ("b", 0.2, 0.2), ("c", 0.1, 0.1)))
    assert note == "RuntimeError: all stages ran"


async def test_a_stage_that_hides_its_cost_counts_at_its_most(tmp_path):
    note, _ = await note_of_failed_order(tmp_path, stages_then(("a", 0.9, None), ("b", 0.2, 0.0)))
    assert "$0.10 of this order's $1.00 is left" in note


async def test_after_a_restart_a_stage_costs_what_it_had_spent(tmp_path):
    async def stopped_halfway(run):
        door.store.note_spent(door.store.begin_stage(run.order, "implement", "pi", "small", 0.9, Caps()), 0.12)
        assert run.left_usd() == pytest.approx(0.1), "while it runs, all of its share is set aside"
        await asyncio.Event().wait()

    async with open_door(tmp_path, stopped_halfway) as door, call_in(door) as sim:
        await sim.call("submit_order", **order())
    async with open_door(tmp_path, stages_then(("again", 0.88, 0.8))) as door, call_in(door) as sim:
        assert (await until_state(sim, "failed"))["note"] == "RuntimeError: all stages ran", "the order may go on with what is left"
        assert [(s["cost_usd"], s["outcome"]) for s in door.store.stages("run-1")] == [(0.12, "failed"), (0.8, "passed")]


async def test_stages_at_the_same_time_cannot_pass_the_cap_together(tmp_path):
    refused = []

    async def pipeline(run):
        async def one():
            try:
                with run.stage("implement", harness="pi", model="small", most_usd=0.4) as work:
                    await asyncio.sleep(0.05)
                    work.cost_usd = 0.01
            except Exception as e:
                refused.append(type(e).__name__)

        await asyncio.gather(one(), one(), one())
        raise RuntimeError("done")

    await note_of_failed_order(tmp_path, pipeline)
    assert refused == ["OverBudget"]


async def test_a_run_budget_covers_all_its_orders(tmp_path):
    async def pipeline(run):
        with run.stage("implement", harness="pi", model="small", most_usd=0.8) as work:
            work.cost_usd = 0.8
        run.go_live({"product_id": run.order.product_id, "version": run.order.kind, "repo_url": "", "commit_sha": "c", "notes": ""}, "http://127.0.0.1:9")

    async with open_door(tmp_path, pipeline, caps=Caps(1.0, 1.5)) as door, call_in(door) as sim:
        product = await live_product(sim)
        await sim.call("submit_order", **order("change-1", kind="change", product_id=product))
        assert "$0.70 of this run's $1.50 is left" in (await until_state(sim, "failed", "change-1"))["note"]


async def test_a_failed_stage_is_kept_with_its_cost(tmp_path):
    async def pipeline(run):
        with run.stage("implement", harness="pi", model="small", most_usd=0.5) as work:
            work.cost_usd = 0.2
            raise ValueError("tests failed")

    _, stages = await note_of_failed_order(tmp_path, pipeline)
    assert [(s["outcome"], s["cost_usd"], s["note"]) for s in stages] == [("failed", 0.2, "ValueError")]


async def test_the_trace_tells_the_story_in_order_without_secrets(tmp_path):
    product = Product(fail_first=1)

    async with serving(product.app) as url:
        async def pipeline(run):
            run.at("building", "implement", f"using {run.order.world.factory_token}")
            with run.stage("implement", harness="pi", model="small", most_usd=0.5) as work:
                work.cost_usd = 0.2
            await releasing(url)(run)

        async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
            pid = await live_product(sim)
            for _ in range(2):
                await sim.call("deliver", product_id=pid, request_id="r-1", kind="ticket.created", virtual_now="now", payload={"do": "it"})
    text = (tmp_path / "traces" / f"{pid}.jsonl").read_text()
    events = [json.loads(line) for line in text.splitlines()]
    assert [e["event"] for e in events] == [
        "order.received", "order.state", "stage.started", "stage.finished", "order.state", "release.live", "order.state",
        "delivery.received", "delivery.attempt_failed", "delivery.finished", "delivery.answered", "delivery.repeated"]
    assert events[1]["note"] == "using [hidden]"
    assert not any(secret in text for secret in (WORLD["factory_token"], WORLD["app_token"], SECRET))


async def test_secrets_stay_hidden_after_a_restart(tmp_path):
    async def never(run):
        await asyncio.Event().wait()

    async with open_door(tmp_path, never) as door, call_in(door) as sim:
        pid = (await sim.call("submit_order", **order()))["product_id"]
    store = Store(tmp_path / "harness.db", tmp_path / "traces")
    store.set_order_state(store.order("run-1", "order-1"), "building", "", WORLD["app_token"])
    store.close()
    assert WORLD["app_token"] not in (tmp_path / "traces" / f"{pid}.jsonl").read_text()


def test_the_harness_knows_no_client():
    names = {client.client_name.split()[0] for client in (SHIFT, FERRY, FERNHALL)} | {w for p in (*PEOPLE, *FERRY.people, *FERNHALL.people) for w in (p.persona_id, p.name.split()[0], p.name)}
    domain = {"refund", "credit", "helpdesk", "payments_", "teamchat", "gift", "tent", "label fee", "passenger", "sailing", "voucher", "harbour", "ferr", "bookings_", "membership", "fob", "coworking", "inbox_", "members_"}
    words = re.compile("|".join([rf"\b{re.escape(w.lower())}\b" for w in names] + [rf"\b{re.escape(w)}" for w in domain]))
    found = {f"{path.name}: {m.group()}" for path in (ROOT / "harness").rglob("*.py") for m in words.finditer(path.read_text().lower())}
    assert not found
    assert all(words.search((ROOT / "twin" / f).read_text().lower()) for f in ("halden.py", "ferry.py", "fernhall.py")), "the search must be able to find them"
