import asyncio
import json
from contextlib import asynccontextmanager

import pytest

from harness.relay import Relay, shape_of
from harness.serve import serving
from tests.conftest import NOW, RELAY_KEY, Product, open_door, order, relayed, releasing, until
from twin.relay import RelayServer

pytestmark = pytest.mark.anyio


class Connected:
    def __init__(self, sim, door, product):
        self.sim, self.door, self.product = sim, door, product

    async def live_product(self) -> str:
        product_id = (await self.sim.call("submit_order", **order()))["product_id"]

        async def is_live():
            return (await self.sim.call("order_status", order_id="order-1"))["state"] == "live"

        await until(is_live)
        return product_id


@asynccontextmanager
async def connected(tmp_path, *, offer_again_s=30.0, product=None, deadline_s=None, takes_s=0.0):
    sim, product = RelayServer(RELAY_KEY, offer_again_s=offer_again_s, deadline_s=deadline_s, takes_s=takes_s), product or Product()
    async with serving(product.app) as url, open_door(tmp_path, releasing(url)) as door:
        async with relayed(door, sim, keep=tmp_path / "shapes.jsonl"):
            yield Connected(sim, door, product)


async def test_every_call_of_the_contract_works_through_the_relay(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        assert (await c.sim.send("health"))["output"]["contract_version"] == "1"
        assert (await c.sim.send("probe"))["output"] == {"ok": True}
        product_id = await c.live_product()
        assert (await c.sim.call("order_status", order_id="order-1"))["release"] == "1"
        sent = {"product_id": product_id, "request_id": "r-1", "kind": "ticket.created", "virtual_now": NOW, "payload": {"do": "x"}}
        first = await c.sim.call("deliver", **sent)
        assert first["status"] == "handled" and first["served_by_version"] == "1"
        assert await c.sim.call("deliver", **sent) == first and c.product.seen == ["r-1"]


async def test_a_quick_answer_is_in_time_when_the_relay_is_slow(tmp_path):
    """Each relay call takes 0.5 s and the deadline is 1.25 s: an acknowledgement before the reply would make it 1.5 s."""
    async with asyncio.timeout(10), connected(tmp_path, deadline_s=1.25, takes_s=0.5) as c:
        assert (await c.sim.send("health"))["output"]["contract_version"] == "1" and c.sim.expired == []


async def test_an_input_sent_as_json_text_is_read_too(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        relay = Relay(c.door, "http://unused", "k")
        assert (await relay._do({"kind": "call", "tool": "submit_order", "input": json.dumps(order())}))["accepted"] is True


async def test_an_item_offered_again_is_done_once(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path, offer_again_s=0.0, product=Product(takes_s=0.3)) as c:
        product_id = await c.live_product()
        answer = await c.sim.call("deliver", product_id=product_id, request_id="r-1", kind="ticket.created", virtual_now=NOW, payload={})
        assert answer["status"] == "handled" and c.product.seen == ["r-1"]


async def test_an_item_offered_again_while_it_is_done_is_not_started_again(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        relay, started, told = Relay(c.door, "http://unused", "k", pause_s=0.01), [], []

        async def slow(item):
            started.append(item["message_id"])
            await asyncio.sleep(0.05)
            return {}

        async def tell(tool, **args):
            told.append(tool)
            return {"status": "accepted"}

        relay._do, relay._tell = slow, tell
        await asyncio.gather(*(relay._handle({"message_id": "m-1", "kind": "call"}) for _ in range(3)))
        assert started == ["m-1"] and told.count("endpoint_reply") == 3


async def test_the_relay_is_entered_again_after_it_was_down(tmp_path):
    async with asyncio.timeout(20), connected(tmp_path, offer_again_s=0.5) as c:
        assert (await c.sim.send("probe"))["output"] == {"ok": True}
        c.sim.refuse_next = 6

        async def is_back():
            return c.sim.refuse_next == 0

        await until(is_back)
        assert (await c.sim.send("probe"))["output"] == {"ok": True}


async def test_a_reply_survives_a_broken_connection(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path, product=Product(takes_s=0.5)) as c:
        product_id = await c.live_product()
        sent = asyncio.create_task(c.sim.call("deliver", product_id=product_id, request_id="r-1", kind="ticket.created",
                                              virtual_now=NOW, payload={}))

        async def has_started():
            return c.product.seen

        await until(has_started)
        c.sim.refuse_next = 4
        assert (await sent)["status"] == "handled" and c.product.seen == ["r-1"]


async def test_an_event_from_the_services_reaches_the_product_once(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        await c.live_product()
        event = ("run-1", "evt-1", "approval.decided", NOW, {"approval_id": "a-1", "decision": "approved"})
        assert await c.sim.webhook(*event) and await c.sim.webhook(*event)

        async def has_arrived():
            return c.product.seen

        assert await until(has_arrived) == ["webhook-evt-1"]
        await asyncio.sleep(0.1)
        assert c.product.seen == ["webhook-evt-1"]
        kept = c.door.store.db.execute("select kind, payload, virtual_now from deliveries").fetchone()
        assert tuple(kept) == ("approval.decided", json.dumps(event[4]), NOW)


async def test_an_event_for_a_run_we_do_not_know_is_not_taken(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        await c.live_product()
        assert not await c.sim.webhook("another-run", "evt-1", "approval.decided", NOW, {})
        assert c.product.seen == []


async def test_what_we_cannot_read_gets_an_error_and_the_next_call_still_works(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        assert (await c.sim.send("surprise"))["error"] == {"code": "not_understood"}
        assert (await c.sim.send("call"))["error"] == {"code": "not_understood"}
        assert (await c.sim.send("call", tool="no_such_tool", input={}))["error"] == {"code": "internal"}
        assert (await c.sim.send("health"))["output"]["contract_version"] == "1"


async def test_only_the_shape_of_an_item_is_kept(tmp_path):
    async with asyncio.timeout(10), connected(tmp_path) as c:
        await c.live_product()
        shapes = (tmp_path / "shapes.jsonl").read_text()
    assert "factory_token" in shapes and "submit_order" not in shapes
    assert "factory-token-value" not in shapes and "app-token-value" not in shapes
    assert shape_of({"kind": "call", "a": [{"b": 1}], "c": []}) == {"kind": "call", "a": [{"b": "int"}], "c": []}
