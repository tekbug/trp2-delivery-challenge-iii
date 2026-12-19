import asyncio
import json
import re

import pytest

from harness.contact import contract_check, look, stand_in
from harness.serve import serving
from tests.conftest import NOW, WORLD, call_in, open_door, order, until, until_state
from twin.world import SmallWorld

pytestmark = pytest.mark.anyio


def world_at(url):
    return WORLD | {"mcp_url": f"{url}/mcp"}


async def test_look_records_the_tools_and_claims_nothing(tmp_path):
    world = SmallWorld(WORLD["factory_token"], WORLD["app_token"])
    async with serving(world.app) as url, open_door(tmp_path, look(tmp_path / "contact")) as door, call_in(door) as sim:
        await sim.call("submit_order", **order(world=world_at(url)))

        async def recorded():
            return list((tmp_path / "contact").glob("*.json"))

        text = (await until(recorded))[0].read_text()
        status = await until_state(sim, "discovering")
        await asyncio.sleep(0.1)
        assert "release" not in status and world.calls == []
    seen = json.loads(text)
    tool = next(t for t in seen["factory"]["tools"] if t["name"] == "helpdesk_get_ticket")
    assert tool["inputSchema"]["required"] == ["ticket_id"], "parameter names are the reason for this mode"
    assert seen["app"]["view"]["people"][0]["persona_id"] == "rosa"
    assert WORLD["factory_token"] not in text and WORLD["app_token"] not in text


async def test_contract_check_walks_the_whole_path_without_claiming_a_product(tmp_path):
    world = SmallWorld(WORLD["factory_token"], WORLD["app_token"])
    async with serving(world.app) as url, serving(stand_in) as product_url:
        async with open_door(tmp_path, contract_check(tmp_path / "c", product_url)) as door, call_in(door) as sim:
            pid = (await sim.call("submit_order", **order(world=world_at(url))))["product_id"]
            await until_state(sim, "live")
            answer = await sim.call("deliver", product_id=pid, request_id="r-1", kind="ticket.created", virtual_now=NOW,
                                    payload={})
            await sim.call("submit_order", **order("change-1", kind="change", product_id=pid, world=world_at(url)))
            await until_state(sim, "live", "change-1")
    assert [name for name, _ in world.calls] == ["mark_build_complete", "report_change_live"]
    release = world.calls[0][1]["release"]
    assert release["product_id"] == pid and re.fullmatch(r"[0-9a-f]{40}", release["commit_sha"])
    assert "No product was built" in release["notes"]
    assert answer["status"] == "deferred", "nothing was handled, so it must not say so"


async def test_an_order_seen_by_look_is_finished_by_the_next_start(tmp_path):
    world = SmallWorld(WORLD["factory_token"], WORLD["app_token"])
    async with serving(world.app) as url, serving(stand_in) as product_url:
        async with open_door(tmp_path, look(tmp_path / "c")) as door, call_in(door) as sim:
            await sim.call("submit_order", **order(world=world_at(url)))
            await until_state(sim, "discovering")
        async with open_door(tmp_path, contract_check(tmp_path / "c", product_url)) as door, call_in(door) as sim:
            await until_state(sim, "live")
    assert [name for name, _ in world.calls] == ["mark_build_complete"]


async def test_a_refused_token_fails_the_order_in_plain_words(tmp_path):
    world = SmallWorld("another-token", "yet-another")
    async with serving(world.app) as url, open_door(tmp_path, look(tmp_path / "c")) as door, call_in(door) as sim:
        await sim.call("submit_order", **order(world=world_at(url)))
        status = await until_state(sim, "failed")
        assert "401" in status["note"] and WORLD["factory_token"] not in status["note"]


async def test_a_world_nobody_can_reach_fails_the_order_with_the_cause_after_its_tries(tmp_path, monkeypatch):
    monkeypatch.setattr("harness.orders.NETWORK_WAIT_S", 0.0)
    async with open_door(tmp_path, look(tmp_path / "c")) as door, call_in(door) as sim:
        await sim.call("submit_order", **order(world=world_at("http://127.0.0.1:9")))
        status = await until_state(sim, "failed")
        assert "ConnectError" in status["note"] and "TaskGroup" not in status["note"]


async def test_a_build_the_world_refuses_fails_with_its_reason(tmp_path):
    world = SmallWorld(WORLD["factory_token"], WORLD["app_token"], refuse_build="repo_url is not reachable")
    async with serving(world.app) as url, serving(stand_in) as product_url:
        async with open_door(tmp_path, contract_check(tmp_path / "c", product_url)) as door, call_in(door) as sim:
            await sim.call("submit_order", **order(world=world_at(url)))
            status = await until_state(sim, "failed")
            assert "mark_build_complete" in status["note"] and "repo_url is not reachable" in status["note"]
