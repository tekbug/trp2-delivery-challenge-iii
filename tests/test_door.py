import asyncio
import json
import time

import httpx2
import pytest

from harness.signature import sign, standard_headers
from harness.serve import serving
from tests.conftest import NOW, SECRET, WORLD, Product, call_in, live_product, open_door, order, release, releasing, until_state

pytestmark = pytest.mark.anyio


async def never(run):
    await asyncio.Event().wait()


@pytest.mark.parametrize("mode, protocol", [("auto", "2026-07-28"), ("legacy", "2025-11-25")])
async def test_describe_answers_both_mcp_versions(tmp_path, mode, protocol):
    async with open_door(tmp_path, never) as door, call_in(door, mode) as sim:
        assert sim.protocol == protocol
        described = await sim.call("describe")
        assert described["contract_version"] == "1"
        assert set(described) == {"contract_version", "name", "version", "repo_url", "harnesses", "models"}


def test_a_signature_is_made_as_the_standard_makes_it():
    """The example that standardwebhooks.com publishes, so that both sides of our own code cannot be wrong in the same way."""
    made = standard_headers("whsec_MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw", "msg_p5jXN8AQM9LWM0D4loKWxJek", b'{"test": 2432232314}', 1614265330)
    assert made["webhook-signature"] == "v1,g0hM9SsE+OTPJTGt/tmIKtSyZlE3uFJELVlNIOLJ1OE="


async def test_only_a_fresh_signed_call_gets_in(tmp_path):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}}).encode()
    now = int(time.time())
    bearer = {"authorization": f"Bearer {SECRET}"}
    cases = {
        "good": (bearer | {"x-simhours-signature": sign(SECRET, body, now)}, body, 200),
        "good, from a hostname we never heard of":
            (bearer | {"x-simhours-signature": sign(SECRET, body, now), "host": "new-tunnel.example.com"}, body, 200),
        "no bearer": ({"x-simhours-signature": sign(SECRET, body, now)}, body, 401),
        "no signature": (bearer, body, 401),
        "signed with another secret": (bearer | {"x-simhours-signature": sign("other", body, now)}, body, 401),
        "body changed after signing": (bearer | {"x-simhours-signature": sign(SECRET, body, now)}, body + b" ", 401),
        "ten minutes old": (bearer | {"x-simhours-signature": sign(SECRET, body, now - 600)}, body, 401),
        "ten minutes ahead": (bearer | {"x-simhours-signature": sign(SECRET, body, now + 600)}, body, 401),
        "nonsense signature": (bearer | {"x-simhours-signature": "t=²,v1=é".encode()}, body, 401),
        "good, by Standard Webhooks": (standard_headers(SECRET, "msg-1", body, now), body, 200),
        "good, the same id again with a new time": (standard_headers(SECRET, "msg-1", body, now + 2), body, 200),
        "standard, body changed after signing": (standard_headers(SECRET, "msg-1", body, now), body + b" ", 401),
        "standard, another id than the signed one": (standard_headers(SECRET, "msg-1", body, now) | {"webhook-id": "msg-2"}, body, 401),
        "standard, signed with another secret": (standard_headers("other", "msg-1", body, now), body, 401),
        "standard, an hour old": (standard_headers(SECRET, "msg-1", body, now - 3600), body, 401),
        "standard, with a bearer but a wrong signature": (
            bearer | standard_headers("other", "msg-1", body, now) | {"x-simhours-signature": sign(SECRET, body, now)}, body, 401),
        "too large": (bearer, b"x" * (4 * 1024 * 1024 + 1), 413),
    }
    async with open_door(tmp_path, never) as door, httpx2.AsyncClient() as http:
        plain = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
        got = {name: (await http.post(door.url, content=content, headers=plain | headers)).status_code
               for name, (headers, content, _) in cases.items()}
        assert got == {name: status for name, (_, _, status) in cases.items()}
        assert (await http.get(door.url.replace("/mcp", "/health"))).json() == {"ok": True}


async def test_a_signed_event_over_https_reaches_the_run_whose_secret_signed_it(tmp_path):
    product, ours, other = Product(), "whsec_b3Vycy1vdXJzLW91cnMtb3Vycw==", "whsec_b3RoZXItb3RoZXItb3RoZXItbw=="
    body = json.dumps({"type": "approval.decided", "timestamp": NOW, "data": {"approval_id": "a-1", "do": "pay"}}).encode()
    async with serving(product.app) as url, open_door(tmp_path, releasing(url)) as door, call_in(door) as sim, httpx2.AsyncClient() as http:
        await sim.call("submit_order", **order(world=WORLD | {"webhook_secret": ours}))
        await until_state(sim, "live")
        await sim.call("submit_order", **order("order-2", run_id="run-2", world=WORLD | {"webhook_secret": "whsec_" + "eA=="}))
        await until_state(sim, "live", "order-2")
        now, base = int(time.time()), door.url.removesuffix("/mcp")
        sent = [await http.post(f"{base}{path}", content=body, headers=standard_headers(secret, "msg-1", body, now))
                for path, secret in (("/webhooks", ours), ("/mcp", ours), ("/", other))]
        assert [s.status_code for s in sent] == [200, 200, 401] and sent[0].json() == {"received": True}
        async with asyncio.timeout(5):
            while not product.seen or door.store.unfinished_deliveries():
                await asyncio.sleep(0.02)
        assert product.seen == ["webhook-msg-1"], "the same event twice is one delivery"


async def test_an_empty_secret_never_starts(tmp_path, monkeypatch):
    monkeypatch.setattr("tests.conftest.SECRET", "")
    with pytest.raises(ValueError):
        async with open_door(tmp_path, never):
            pass


async def test_an_order_is_accepted_at_once_and_worked_on_behind(tmp_path):
    go = asyncio.Event()

    async def pipeline(run):
        run.at("discovering", "ask", "2 of 9 questions answered")
        await go.wait()
        run.go_live(release(run.order.product_id, "1"), "http://127.0.0.1:9")

    async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
        async with asyncio.timeout(2):
            submitted = await sim.call("submit_order", **order())
        assert submitted["accepted"] and submitted["product_id"]
        status = await until_state(sim, "discovering")
        assert (status["stage"], status["note"]) == ("ask", "2 of 9 questions answered") and "release" not in status
        go.set()
        status = await until_state(sim, "live")
        assert status["release"] == "1", "the contract wants the version, not the whole release"


async def test_the_same_order_twice_is_one_order(tmp_path):
    started = []

    async def pipeline(run):
        started.append(run.order.run_id)
        run.go_live(release(run.order.product_id, "1"), "http://127.0.0.1:9")

    async with open_door(tmp_path, pipeline) as door, call_in(door) as sim, call_in(door, "legacy") as again:
        one, two = await asyncio.gather(sim.call("submit_order", **order()), again.call("submit_order", **order()))
        await until_state(sim, "live")
        assert one == two and one["accepted"], "Sim Hours compares the whole answer"
        assert started == ["run-1"]
        other = await sim.call("submit_order", **order(run_id="run-2"))
        await until_state(sim, "live")
        assert other["product_id"] != one["product_id"]
        assert started == ["run-1", "run-2"]


async def test_fields_we_do_not_know_do_not_lose_the_order(tmp_path):
    async with open_door(tmp_path, releasing("http://127.0.0.1:9")) as door, call_in(door) as sim:
        sent = order(world=WORLD | {"region": "us"}, priority="high")
        assert (await sim.call("submit_order", **sent))["accepted"]


async def test_a_change_needs_a_product_and_waits_its_turn(tmp_path):
    first_may_finish = asyncio.Event()
    log = []

    async def pipeline(run):
        log.append(f"start {run.order.kind}")
        if run.order.kind == "new_product":
            await first_may_finish.wait()
        run.go_live(release(run.order.product_id, str(len(log))), "http://127.0.0.1:9")
        log.append(f"end {run.order.kind}")

    async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
        refused = await sim.call("submit_order", **order("change-0", kind="change", product_id="nobody"))
        assert not refused["accepted"]
        product = (await sim.call("submit_order", **order()))["product_id"]
        change = await sim.call("submit_order", **order("change-1", kind="change", product_id=product))
        assert change == {"accepted": True, "product_id": product, "message": "Accepted."}
        first_may_finish.set()
        await until_state(sim, "live", "change-1")
        assert log == ["start new_product", "end new_product", "start change", "end change"]


async def test_a_failed_order_says_why_without_its_tokens(tmp_path):
    async def pipeline(run):
        run.at("building", "implement")
        raise RuntimeError(f"401 for {run.order.world.factory_token} and {run.order.model_gateway['api_key']}")

    async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
        await sim.call("submit_order", **order(model_gateway={"api_key": "gateway-key-value", "openai": "http://m"}))
        status = await until_state(sim, "failed")
        assert status["stage"] == "implement"
        assert status["note"] == "RuntimeError: 401 for [hidden] and [hidden]"


async def test_an_order_whose_service_timed_out_goes_on_and_any_other_failure_ends_it(tmp_path, monkeypatch):
    monkeypatch.setattr("harness.orders.NETWORK_WAIT_S", 0.0)
    tries = []

    async def pipeline(run):
        tries.append(run.order.order_id)
        if len(tries) == 1:
            raise BaseExceptionGroup("unhandled errors in a TaskGroup", [httpx2.ReadTimeout("")])
        if run.order.order_id == "order-2":
            raise RuntimeError("the mold has no rules")
        run.at("live", "done")

    async with open_door(tmp_path, pipeline) as door, call_in(door) as sim:
        await sim.call("submit_order", **order())
        assert (await until_state(sim, "live"))["state"] == "live"
        await sim.call("submit_order", **order("order-2", run_id="run-2"))
        assert (await until_state(sim, "failed", "order-2"))["note"] == "RuntimeError: the mold has no rules"
    assert tries == ["order-1", "order-1", "order-2"]


async def test_a_restart_resumes_the_order_it_interrupted(tmp_path):
    async with open_door(tmp_path, never) as door, call_in(door) as sim:
        product = (await sim.call("submit_order", **order()))["product_id"]
    async with open_door(tmp_path, releasing("http://127.0.0.1:9")) as door, call_in(door) as sim:
        assert (await until_state(sim, "live"))["release"] == "1"
        assert door.store.live_release(product).version == "1"

    async def must_not_run(run):
        raise AssertionError("a finished order started again")

    async with open_door(tmp_path, must_not_run) as door, call_in(door) as sim:
        await asyncio.sleep(0.1)
        assert (await sim.call("order_status", order_id="order-1"))["state"] == "live"


async def test_an_unknown_order_is_reported_as_failed(tmp_path):
    async with open_door(tmp_path, never) as door, call_in(door) as sim:
        assert (await sim.call("order_status", order_id="nobody"))["state"] == "failed"


async def test_live_product_helper_gives_a_product(tmp_path):
    async with open_door(tmp_path, releasing("http://127.0.0.1:9")) as door, call_in(door) as sim:
        assert (await live_product(sim)).startswith("halden-trail-")
