import asyncio
import json

import pytest

from tests.conftest import NOW, Product, call_in, live_product, open_door, order, release, releasing, until, until_state
from harness.serve import serving

pytestmark = pytest.mark.anyio


def ticket(product_id, request_id="r-1", do="a refund"):
    return {"product_id": product_id, "request_id": request_id, "kind": "ticket.created", "virtual_now": NOW,
            "payload": {"do": do}}


async def test_a_delivery_reaches_the_live_version_once(tmp_path):
    product = Product()
    async with serving(product.app) as url, open_door(tmp_path, releasing(url, "7")) as door, call_in(door) as sim:
        pid = await live_product(sim)
        first = await sim.call("deliver", **ticket(pid))
        assert first == {"request_id": "r-1", "status": "handled", "served_by_version": "7", "summary": "did a refund"}
        assert await sim.call("deliver", **ticket(pid, do="another refund")) == first
        assert product.seen == ["r-1"]


async def test_a_retry_that_overtakes_the_first_call_acts_once(tmp_path):
    product = Product(takes_s=0.3)
    async with serving(product.app) as url, open_door(tmp_path, releasing(url)) as door:
        async with call_in(door) as sim, call_in(door, "legacy") as again:
            pid = await live_product(sim)
            answers = await asyncio.gather(sim.call("deliver", **ticket(pid)), again.call("deliver", **ticket(pid)))
            assert answers[0] == answers[1] and answers[0]["status"] == "handled"
            assert product.seen == ["r-1"]


async def test_slow_work_is_deferred_in_time_then_finished(tmp_path):
    product = Product(takes_s=0.6)
    async with serving(product.app) as url, open_door(tmp_path, releasing(url), answer_within_s=0.2) as door:
        async with call_in(door) as sim:
            pid = await live_product(sim)
            first = await sim.call("deliver", **ticket(pid))
            assert first["status"] == "deferred"

            async def outcome():
                return door.store.delivery(pid, "r-1")["final_outcome"]

            assert json.loads(await until(outcome))["status"] == "handled"
            assert await sim.call("deliver", **ticket(pid)) == first, "the first answer must not change"
            assert product.seen == ["r-1"]


async def test_a_call_does_not_wait_for_a_version_that_does_not_exist(tmp_path):
    async def still_building(run):
        await asyncio.sleep(60)

    async with open_door(tmp_path, still_building, answer_within_s=30, answer_without_version_s=0.2) as door, call_in(door) as sim:
        pid = (await sim.call("submit_order", **order()))["product_id"]
        async with asyncio.timeout(5):
            assert (await sim.call("deliver", **ticket(pid)))["status"] == "deferred"


async def test_a_failing_product_is_tried_again(tmp_path):
    product = Product(fail_first=3)
    async with serving(product.app) as url, open_door(tmp_path, releasing(url)) as door, call_in(door) as sim:
        pid = await live_product(sim)
        assert (await sim.call("deliver", **ticket(pid)))["status"] == "handled"
        assert product.seen == ["r-1"]


async def test_a_delivery_for_a_product_nobody_ordered_is_rejected(tmp_path):
    async with open_door(tmp_path, releasing("http://127.0.0.1:9")) as door, call_in(door) as sim:
        assert (await sim.call("deliver", **ticket("nobody")))["status"] == "rejected"


async def test_a_restart_finishes_what_it_had_accepted(tmp_path):
    async with open_door(tmp_path, releasing("http://127.0.0.1:9"), answer_within_s=0.1) as door, call_in(door) as sim:
        pid = await live_product(sim)
        assert (await sim.call("deliver", **ticket(pid)))["status"] == "deferred"
    product = Product()
    async with serving(product.app) as url, open_door(tmp_path, releasing(url, "2")) as door, call_in(door) as sim:
        await sim.call("submit_order", **order("change-1", kind="change", product_id=pid))

        async def outcome():
            return door.store.delivery(pid, "r-1")["final_outcome"]

        assert json.loads(await until(outcome))["served_by_version"] == "2"
        assert product.seen == ["r-1"]


async def test_no_delivery_is_lost_while_versions_switch(tmp_path):
    old, new = Product(takes_s=0.05), Product(takes_s=0.05)
    async with serving(old.app) as old_url, serving(new.app) as new_url:
        async def pipeline(run):
            version, url = ("1", old_url) if run.order.kind == "new_product" else ("2", new_url)
            run.go_live(release(run.order.product_id, version), url)

        async with open_door(tmp_path, pipeline) as door, call_in(door) as sim, call_in(door) as traffic:
            pid = await live_product(sim)

            async def send(n):
                await asyncio.sleep(n * 0.005)
                return await traffic.call("deliver", **ticket(pid, f"r-{n}"))

            sending = [asyncio.create_task(send(n)) for n in range(80)]
            await asyncio.sleep(0.15)
            await sim.call("submit_order", **order("change-1", kind="change", product_id=pid))
            await until_state(sim, "live", "change-1")
            answers = await asyncio.gather(*sending)
            after = await sim.call("deliver", **ticket(pid, "r-after"))

    assert [a["status"] for a in answers] == ["handled"] * 80
    assert sorted(old.seen + new.seen) == sorted([f"r-{n}" for n in range(80)] + ["r-after"]), "each request once"
    served = {a["request_id"]: a["served_by_version"] for a in answers}
    assert {r for r, v in served.items() if v == "1"} == set(old.seen) and old.seen
    assert {r for r, v in served.items() if v == "2"} == set(new.seen) - {"r-after"} and len(new.seen) > 1
    assert after["served_by_version"] == "2"


async def test_repeating_a_deferred_request_does_not_wait_again(tmp_path):
    product = Product(takes_s=2)
    async with serving(product.app) as url, open_door(tmp_path, releasing(url), answer_within_s=0.5) as door:
        async with call_in(door) as sim:
            pid = await live_product(sim)
            first = await sim.call("deliver", **ticket(pid))
            async with asyncio.timeout(0.3):
                assert await sim.call("deliver", **ticket(pid)) == first
            assert first["status"] == "deferred"


async def test_overlapping_callers_are_told_the_same_thing(tmp_path):
    product = Product(takes_s=0.6)
    async with serving(product.app) as url, open_door(tmp_path, releasing(url), answer_within_s=0.4) as door:
        async with call_in(door) as sim, call_in(door) as again:
            pid = await live_product(sim)
            first = asyncio.create_task(sim.call("deliver", **ticket(pid)))
            await asyncio.sleep(0.3)
            second = await again.call("deliver", **ticket(pid))
            assert (await first)["status"] == "deferred"
            assert second == await first


async def test_an_earlier_version_can_go_live_again(tmp_path):
    one, two, one_restarted = Product(), Product(), Product()
    async with serving(one.app) as u1, serving(two.app) as u2, serving(one_restarted.app) as u3:
        plan = iter([("1", u1), ("2", u2), ("1", u3)])

        async def pipeline(run):
            version, url = next(plan)
            run.go_live(release(run.order.product_id, version), url)

        async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
            pid = await live_product(sim)
            served = [(await sim.call("deliver", **ticket(pid, "r-1")))["served_by_version"]]
            for n in (2, 3):
                await sim.call("submit_order", **order(f"change-{n}", kind="change", product_id=pid))
                await until_state(sim, "live", f"change-{n}")
                served.append((await sim.call("deliver", **ticket(pid, f"r-{n}")))["served_by_version"])
        assert served == ["1", "2", "1"]
        assert (one.seen, two.seen, one_restarted.seen) == (["r-1"], ["r-2"], ["r-3"])


async def test_an_order_that_goes_live_again_after_a_restart_stays_live(tmp_path):
    before, after = Product(), Product()
    async with serving(before.app) as u1, serving(after.app) as u2:

        async def pipeline(run):
            for url in (u1, u2):
                run.go_live(release(run.order.product_id, "1"), url)

        async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
            pid = await live_product(sim)
            assert (await sim.call("deliver", **ticket(pid, "r-1")))["served_by_version"] == "1"
            assert (before.seen, after.seen, len(door.store.releases(pid))) == ([], ["r-1"], 1)
            assert door.store.live_release(pid).url == u2, "without a live version nobody can say who began what"
