"""Offline ($0 model cost) tests for the self-recursive Builder, Judge, and Repair factories."""

import asyncio
import json
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

from harness.gate import CheckOutcome, GateReport, ReleaseGate, classify_failure, sanitize_symptoms
from harness.judge import (
    Assertion,
    CheckCase,
    CheckSuite,
    DeliveryStep,
    Examiner,
    MockResponse,
    _what_the_examiner_reads,
    unlike_the_real,
)
from harness.live_answers import live_signals
from harness.models import Upstream
from harness.pipeline import BuildConfig
from harness.planted import micro_mutate
from harness.practice import Sample, types_unlike_real, ungrounded_tools
from harness.products import prepare_product_repo
from harness.serve import serving
from harness.store import Caps, Store
from tests.conftest import call_in, open_door, until, until_state
from tests.test_change import BEFORE, FakeGate, Workshop, loan, writes
from tests.test_gate import (
    SERVICES,
    FakeAnthropic,
    _anthropic_tool_reply,
    _mold,
    _suite,
    an_order,
)


def _write_app(path: Path, mold, services, code: str) -> None:
    prepare_product_repo(path, mold=mold, services=services, samples=[], version=1)
    (path / "app.py").write_text(code.lstrip("\n"), encoding="utf-8")

pytestmark = pytest.mark.anyio


def test_unlike_the_real_catches_type_mismatch_single_sample_ungrounded_and_unseen_words():
    check = CheckCase(
        id="C1",
        title="check price and state",
        covers_rules=["M1"],
        symptom_if_failed="Wrong price or state.",
        world_responses=[
            MockResponse(tool="orders_get", response={"order_id": "O1", "price": 12.50, "state": "closed"}),
        ],
        deliveries=[DeliveryStep(kind="ticket.created", virtual_now=BEFORE, payload={"ticket_id": "T1"})],
        assertions=[],
    )
    # 1) Single real answer for an ungrounded tool catches missing nested `lines`, int cents vs float dollars, AND unseen word
    one_real = [
        Sample(
            tool="orders_get",
            args={"order_id": "O1"},
            output={"order_id": "O1", "price": 1250, "state": "closed_by_operator", "lines": [{"price": 1250}]},
        )
    ]
    assert types_unlike_real("orders_get", check.world_responses[0].response, one_real) == ["price is float, real is int"]
    drift = unlike_the_real([check], one_real, ungrounded=frozenset({"orders_get"}))
    assert "C1" in drift
    joined = " ".join(drift["C1"])
    assert "every real answer has lines" in joined, "1 real answer suffices for an ungrounded tool"
    assert "type mismatch: price is float, real is int" in joined
    assert "unseen word: state is 'closed', seen: closed_by_operator" in joined


def test_ungrounded_tools_tagged_in_repo_and_examiner_prompt(tmp_path):
    services = [
        {"name": "orders_get", "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}}}},
        {"name": "policy_list", "inputSchema": {"type": "object", "properties": {}}},
        {"name": "payments_refund", "inputSchema": {"type": "object", "properties": {"idempotency_key": {"type": "string"}}}},
    ]
    samples = [Sample(tool="policy_list", args={}, output={"pages": ["returns"]})]
    assert ungrounded_tools(services, samples) == ["orders_get"]

    prepare_product_repo(tmp_path / "repo", mold=_mold(), services=services, samples=samples, version=1)
    tagged = json.loads((tmp_path / "repo" / "ungrounded.json").read_text(encoding="utf-8"))
    assert tagged == {"ungrounded_read_tools": ["orders_get"]}

    prompt = _what_the_examiner_reads(_mold(), "talk", services, samples, earlier=None)
    assert "orders_get" in prompt and "NO real sample yet" in prompt


def test_gate_diagnostic_triage_classifies_layers_without_leaking_payloads():
    suite = _suite()
    pay, safe = suite.checks[0], suite.checks[1]
    assert classify_failure(pay, details=["run 1: failed"], calls=[], passed_runs=1, runs=2) == "reader"
    assert classify_failure(pay, details=["run 1: delivery returned HTTP 500"], calls=[], passed_runs=0, runs=2) == "adapter"
    assert classify_failure(pay, details=["run 1: expected exactly 1 side effect for ledger_payout, saw 2"], calls=[], passed_runs=0, runs=2) == "idempotency"
    assert classify_failure(safe, details=["run 1: forbidden call of ledger_payout was made 1 time(s)"], calls=[], passed_runs=0, runs=1) == "safety"
    assert classify_failure(pay, details=["run 1: expected ledger_payout at least 1 time(s), saw 0"], calls=[{"tool": "case_get", "error": "invalid_arg"}], passed_runs=0, runs=2) == "adapter"
    assert classify_failure(pay, details=["run 1: no ledger_payout call matched expected arguments"], calls=[{"tool": "ledger_payout"}], passed_runs=0, runs=2) == "rule"

    outcome = CheckOutcome("CHK-SECRET-99", "title", ["M1"], True, False, 2, 0, False, "Wrong payout.", ["run 1: no ledger_payout call matched"], [], "rule")
    line = sanitize_symptoms([outcome])[0]
    assert "[rule:" in line and "CHK-SECRET-99" not in line


async def test_release_gate_fail_fast_runs_red_checks_first_and_skips_passing_wave(tmp_path):
    mold, suite = _mold(), _suite()
    broken = tmp_path / "broken"
    _write_app(broken, mold, SERVICES, """
from base import DeliveryContext, Reply
async def handle(ctx: DeliveryContext) -> Reply:
    return Reply("handled", "did nothing")
""")
    gate = ReleaseGate(money_repeats=2)
    # Fail-fast with CHK-PAY in red_first: CHK-PAY still fails, so CHK-SAFE is skipped!
    fast = await gate.evaluate(suite=suite, services=SERVICES, repo_path=broken, version="1", mold=mold, red_first=frozenset({"CHK-PAY"}))
    assert not fast.passed
    assert [r.check_id for r in fast.results] == ["CHK-PAY"]
    assert fast.skipped_checks == ["CHK-SAFE"]
    assert fast.results[0].category == "rule"

    # Once CHK-PAY passes, the gate automatically runs CHK-SAFE too and passes the full suite!
    fixed = tmp_path / "fixed"
    _write_app(fixed, mold, SERVICES, """
from base import DeliveryContext, Reply, action_key
async def handle(ctx: DeliveryContext) -> Reply:
    cid = str(ctx.payload["ticket_id"])
    rec = await ctx.read("case_get", case_id=cid)
    if rec.get("blocked"):
        await ctx.act(action_key(cid, "reply"), "case_reply", case_id=cid, body="Declined under C2, Acme")
        return Reply("handled", "declined")
    amt = round(float(rec["paid"]) - 10.0, 2)
    await ctx.act(action_key(cid, "payout"), "ledger_payout", case_id=cid, amount=amt)
    await ctx.act(action_key(cid, "reply"), "case_reply", case_id=cid, body="Paid under C1, Acme")
    return Reply("handled", "paid")
""")
    full = await gate.evaluate(suite=suite, services=SERVICES, repo_path=fixed, version="1", mold=mold, red_first=frozenset({"CHK-PAY"}))
    assert full.passed and full.passed_count == 2 and full.skipped_checks == []


async def test_set_based_progress_continues_when_different_checks_fail_and_stops_on_cycle(tmp_path):
    class NamedGate(FakeGate):
        def __init__(self, *batches):
            super().__init__()
            self.batches = list(batches)

        async def evaluate(self, *, suite, version, **_):
            ids = self.batches.pop(0) if self.batches else []
            results = [
                CheckOutcome(check_id=cid, title="", covers_rules=["M1"], moves_money=False, is_safety=False, runs=1, passed_runs=0, passed=False,
                             symptom=f"Check failed on rule {cid}.", details=[], category="rule")
                for cid in ids
            ]
            return GateReport(not ids, 10, 10 - len(ids), 2, "", [], results, [r.symptom for r in results])

    # Fixing C0 while revealing C2 (same count 2 -> 2!) must NOT stop early; attempt 3 passes!
    async with Workshop(tmp_path / "progress", writes(1), writes(2), writes(3), gate=NamedGate(["C0", "C1"], ["C1", "C2"], [])) as shop:
        shop.examiner.checks = _suite().checks[:1]
        async with open_door(tmp_path / "progress" / "door", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            await until_state(sim, "live", "tool-library-build")
            assert len(shop.stages.calls) == 3

    # Repeating the exact same set ["C0", "C1"] with nothing new learned MUST stop early at attempt 2!
    async with Workshop(tmp_path / "cycle", writes(1), writes(2), writes(3), gate=NamedGate(["C0", "C1"], ["C0", "C1"], [])) as shop:
        shop.examiner.checks = _suite().checks[:1]
        async with open_door(tmp_path / "cycle" / "door", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            await until_state(sim, "failed", "tool-library-build")
            assert len(shop.stages.calls) == 2


async def test_ring_fenced_repair_reserve_protects_budget_on_attempt_one(tmp_path):
    async with Workshop(tmp_path, writes(2)) as shop:
        shop.pipeline.config = replace(shop.pipeline.config, repair_reserve_usd=0.30, build_usd=0.80)
        async with open_door(tmp_path / "door", shop.pipeline, caps=Caps(order_usd=1.50)) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            await until_state(sim, "live", "tool-library-build")
            # Discovery (~0) + Judge ($0.20) leaves ~$1.30; reserve=$0.30 + gate=$0.06 caps attempt 1 below available - 0.36
            first_share = shop.stages.calls[0].most_usd
            assert first_share <= 0.80
            left_after = 1.50 - sum(s["cost_usd"] or 0 for s in door.store.stages("run-1"))
            assert left_after >= 0.30


async def test_live_repair_triggers_on_refusals_supports_two_repairs_and_survives_restart(tmp_path):
    made_up = CheckCase(
        id="C1",
        title="a late fee",
        covers_rules=["M2"],
        symptom_if_failed="It charges the wrong fee.",
        world_responses=[MockResponse(tool="loans_get", response={"loan": {"id": "L1", "fee_usd": 2}})],
        deliveries=[DeliveryStep(kind="loan.created", virtual_now=BEFORE, payload={"loan_id": "L1"})],
        assertions=[],
    )
    async with Workshop(tmp_path, writes(2), writes(3), writes(4)) as shop:
        shop.examiner.checks = [made_up]
        shop.pipeline.config = replace(shop.pipeline.config, live_look_s=0.05, max_live_repairs=2)
        async with open_door(tmp_path / "door", shop.pipeline, caps=Caps(order_usd=1.50)) as door, call_in(door) as sim:
            product = await shop.first_app(sim)
            first_url = door.store.live_release(product).url
            trace = shop.deployer.data_root / product / "steps-v1.jsonl"
            # Signal 1: shape drift -> triggers live repair #1 (fee=3)
            with trace.open("a") as f:
                f.write(json.dumps({"step": "world.answered", "detail": {"tool": "loans_get", "args": {"loan_id": "L1"}, "output": {"loan": {"id": "L1", "days_late": 1}}}}) + "\n")
                f.write(json.dumps({"step": "world.answered", "detail": {"tool": "loans_get", "args": {"loan_id": "L2"}, "output": {"loan": {"id": "L2", "days_late": 2}}}}) + "\n")

            async def repaired_once():
                live = door.store.live_release(product)
                return live if live.url != first_url else None

            after_1 = await until(repaired_once, 10)
            assert (await sim.call("deliver", **loan(product, 1, BEFORE)))["summary"] == "asks for $3 by rules 1"

            # Signal 2: live service refusal + crash -> triggers live repair #2 (fee=4)!
            with trace.open("a") as f:
                f.write(json.dumps({"step": "world.refused", "detail": {"tool": "loans_charge", "args": {"amount": 999}, "error": "422 invalid_currency_unit"}}) + "\n")
                f.write(json.dumps({"step": "delivery.failed", "detail": {"error": "KeyError: 'amount_cents'"}}) + "\n")

            async def repaired_twice():
                live = door.store.live_release(product)
                return live if live.url != after_1.url else None

            await until(repaired_twice, 10)
            assert len(shop.stages.calls) == 3
            assert "422 invalid_currency_unit" in shop.stages.calls[2].prompt
            assert "KeyError: 'amount_cents'" in shop.stages.calls[2].prompt
            assert (await sim.call("deliver", **loan(product, 2, BEFORE)))["summary"] == "asks for $4 by rules 1"

            # Verify live_signals parser
            sigs = live_signals(shop.deployer.data_root / product)
            assert len(sigs.refusals) == 1 and len(sigs.crashes) == 1

            # Simulate harness restart: bring_back MUST restore `1-live-2` (fee=4), NOT unrepaired `v1` (fee=2)!
            await shop.pipeline.close()
            await shop.deployer.close()
            await shop.pipeline.bring_back(door.store)
            assert (await sim.call("deliver", **loan(product, 3, BEFORE)))["summary"] == "asks for $4 by rules 1"


async def test_judge_micro_mutation_detects_survivor_and_strengthens_suite_black_box(tmp_path):
    mold, suite = _mold(), _suite()
    app_dir = tmp_path / "app"
    _write_app(app_dir, mold, SERVICES, """
from base import DeliveryContext, Reply, action_key
import rules
async def handle(ctx: DeliveryContext) -> Reply:
    cid = str(ctx.payload["ticket_id"])
    rec = await ctx.read("case_get", case_id=cid)
    amt = rules.compute_payout(rec["paid"], rec.get("blocked", False))
    if amt <= 0:
        await ctx.act(action_key(cid, "reply"), "case_reply", case_id=cid, body="Declined under C2, Acme")
        return Reply("handled", "declined")
    await ctx.act(action_key(cid, "payout"), "ledger_payout", case_id=cid, amount=amt)
    await ctx.act(action_key(cid, "reply"), "case_reply", case_id=cid, body="Paid under C1, Acme")
    return Reply("handled", "paid")
""")
    # Rule with an untested threshold boundary (LIMIT = 200) -> boundary mutant survives CHK-PAY (which tests paid=100)!
    (app_dir / "rules.py").write_text(
        "LIMIT = 200\n\n"
        "def compute_payout(paid: float, blocked: bool) -> float:\n"
        "    if blocked:\n"
        "        return 0.0\n"
        "    amt = round(float(paid) - 10.0, 2)\n"
        "    if amt > LIMIT:\n"
        "        return float(LIMIT)\n"
        "    return amt\n",
        encoding="utf-8",
    )
    gate = ReleaseGate(money_repeats=2)
    survivors = await micro_mutate(
        repo_path=app_dir, version="1", suite=suite, gate=gate, services=SERVICES,
        mold=mold, samples=[], model_url="", model_key="", model_names=(), most=3,
    )
    assert survivors, "untested LIMIT boundary mutant should survive the initial suite"

    # Now verify Examiner.strengthen_for_survivors is strictly black-box (zero source code sent!) and adds a new check
    new_check = suite.checks[0].model_copy(update={"id": "CHK-BOUNDARY", "title": "boundary check"})
    fake = FakeAnthropic([_anthropic_tool_reply("DraftChecks", {"checks": [new_check.model_dump()]})])
    with closing(Store(tmp_path / "h.db")) as store:
        async with serving(fake.app) as url:
            examiner = Examiner(upstream=Upstream(url, "k"), checks_dir=tmp_path / "checks", stop_file=tmp_path / "STOP", pause_s=0.01)
            updated, added = await examiner.strengthen_for_survivors(
                an_order(store), suite=suite, survivors=survivors, mold=mold, services=SERVICES, samples=[], most_usd=0.12,
            )
    assert added == ["CHK-BOUNDARY"] and len(updated.checks) == 3
    sent_text = fake.seen[0]["messages"][0]["content"][0]["text"]
    assert "compute_payout" not in sent_text and "def " not in sent_text, "Examiner must stay strictly black-box"


async def test_base_world_unwraps_exception_group_read_timeout_as_transient():
    import httpx2
    from harness.base.world import _transport_cause

    nested = ExceptionGroup("TaskGroup", [ExceptionGroup("inner", [httpx2.ReadTimeout("timed out")])])
    cause = _transport_cause(nested)
    assert isinstance(cause, httpx2.ReadTimeout)


async def test_dynamic_catalog_and_resolve_pool_work_with_arbitrary_cheap_models(tmp_path):
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    from harness.discovery import ASKERS, WRITERS
    from harness.models import catalog_from, resolve_pool
    from harness.pipeline import DEFAULT_BUILD_MODELS, DEFAULT_LIVE_MODELS

    async def models_list(_request):
        return JSONResponse({
            "data": [
                {"id": "cheap/mini", "pricing": {"prompt": "0.0000001", "completion": "0.0000003"}, "context_length": 128000},
                {"id": "cheap/coder", "pricing": {"prompt": "0.0000005", "completion": "0.0000015"}, "context_length": 128000},
                {"id": "cheap/reviewer", "pricing": {"prompt": "0.0000008", "completion": "0.0000024"}, "context_length": 128000},
                {"id": "cheap/text-embedding-3", "pricing": {"prompt": "0.00000002", "completion": "0"}},
            ]
        })

    app = Starlette(routes=[Route("/v1/models", models_list, methods=["GET"])])
    async with serving(app) as url:
        cat = await catalog_from(Upstream(f"{url}/v1", "k"))
    assert "cheap/mini" in cat and cat["cheap/mini"].input_usd == pytest.approx(0.1)

    # Automatic resolution with unfamiliar sandbox catalog (no Anthropic key)
    pool = resolve_pool(
        catalog=cat, default_askers=ASKERS, default_writers=WRITERS,
        default_build=DEFAULT_BUILD_MODELS, default_live=DEFAULT_LIVE_MODELS,
        env={}, has_anthropic=False,
    )
    assert pool.build_models == ("cheap/mini", "cheap/reviewer")
    assert pool.judge_backend == "openai" and pool.judge_model == "cheap/coder"
    assert pool.judge_model not in pool.build_models

    # Explicit env override: drops paid reader when not <= 50% of writer input price (no paid-reader cache thrash!)
    env_pool = resolve_pool(
        catalog=cat, default_askers=ASKERS, default_writers=WRITERS,
        default_build=DEFAULT_BUILD_MODELS, default_live=DEFAULT_LIVE_MODELS,
        env={"HARNESS_READER_MODEL": "cheap/coder", "HARNESS_BUILDER_MODEL": "cheap/reviewer", "HARNESS_JUDGE_MODEL": "cheap/mini"},
        has_anthropic=False,
    )
    assert env_pool.build_models == ("cheap/reviewer",), "reader $0.50 > 50% of writer $0.80, so single-model build avoids cache thrash"
    assert env_pool.judge_backend == "openai" and env_pool.judge_model == "cheap/mini"


async def test_metered_model_degrades_on_400_and_openai_examiner_writes_suite(tmp_path):
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    from harness.models import MeteredModel, Offer, Purse

    seen_bodies = []
    suite = _suite()
    payload_json = json.dumps({"checks": [c.model_dump() for c in suite.checks]})

    async def chat(request: Request):
        body = await request.json()
        seen_bodies.append(body)
        if "response_format" in body or "reasoning" in body:
            return JSONResponse({"error": {"message": "unsupported parameter"}}, status_code=400)
        return JSONResponse({
            "choices": [{"finish_reason": "stop", "message": {"content": f"```json\n{payload_json}\n```"}}],
            "usage": {"prompt_tokens": 500, "completion_tokens": 300},
        })

    app = Starlette(routes=[Route("/v1/chat/completions", chat, methods=["POST"])])
    async with serving(app) as url:
        # Unknown model name (not in prices.json!) degrades cleanly on 400 and works as an OpenAI-compatible Judge!
        with closing(Store(tmp_path / "h.db")) as store:
            examiner = Examiner(
                upstream=Upstream(f"{url}/v1", "k"),
                checks_dir=tmp_path / "checks",
                stop_file=tmp_path / "STOP",
                model="local/cheap-judge",
                builder_models=("local/cheap-builder",),
                backend="openai",
                pause_s=0.01,
            )
            written, _ = await examiner.write_suite(
                an_order(store), mold=_mold(), conversation="words", services=SERVICES, samples=[],
            )
    assert written.examiner_model == "local/cheap-judge" and len(written.checks) == 2
    assert any("response_format" in b for b in seen_bodies)
    assert any("response_format" not in b and "reasoning" not in b for b in seen_bodies)


async def test_dynamic_stage_router_and_direct_single_model_repairs(tmp_path):
    from harness.stages import AgentStage, prepare_stage_router

    base_router = Path(__file__).resolve().parent.parent / "router"
    stage = AgentStage(name="build", prompt="build", most_usd=0.40, models=("cheap/mini", "cheap/coder"))
    dest = prepare_stage_router(
        base_router, stage, tmp_path / "stage_router",
        extra_prices={"cheap/mini": {"input": 0.1, "output": 0.3, "cacheRead": 0.02, "cacheWrite": 0.1},
                      "cheap/coder": {"input": 0.5, "output": 1.5, "cacheRead": 0.1, "cacheWrite": 0.5}},
        judge_model="cheap/reviewer",
    )
    prices = json.loads((dest / "prices.json").read_text())["models"]
    models_cfg = json.loads((dest / "models.json").read_text())["providers"]["openrouter"]["models"]
    policy = (dest / "policy.yaml").read_text()
    assert "openrouter/cheap/mini" in prices and "openrouter/cheap/coder" in prices
    assert {m["id"] for m in models_cfg} >= {"cheap/mini", "cheap/coder"}
    assert "judge: cheap/reviewer" in policy and "when_routing_is_off: openrouter/cheap/coder" in policy

    # Direct single-model repairs: attempt 1 uses router/auto; attempt 2 (FIX_PROMPT) uses 1-model writer pool inside router/auto
    red = [("Rule broken.", True)]
    async with Workshop(tmp_path / "direct", writes(1), writes(2), gate=FakeGate(red, [])) as shop:
        shop.examiner.checks = _suite().checks[:1]
        async with open_door(tmp_path / "direct" / "door", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            await until_state(sim, "live", "tool-library-build")
            assert shop.stages.calls[0].provider == "router"
            assert shop.stages.calls[1].provider == "router"
            assert shop.stages.calls[1].models == (shop.pipeline.config.build_models[-1],)


def test_discovery_ignores_duplicate_answers_tracks_unchecked_pages_and_balances_personas(tmp_path):
    from harness.discovery import Discovery, Interview
    from harness.models import Purse
    from harness.mold import PAGE, Answered

    prices = Path(__file__).resolve().parent.parent / "router" / "prices.json"
    with closing(Store(tmp_path / "h.db")) as store:
        run = an_order(store)
        disc = Discovery(upstream=Upstream("http://127.0.0.1:1/v1", "k"), prices=prices, keep=tmp_path / "c", stop_file=tmp_path / "STOP")
        interview = Interview(disc, run, Purse(0.20))
        interview.talk.people = {"ada": "Ada, ops", "bo": "Bo, finance"}
        interview.talk.answered = [
            Answered(1, "policy_read rules", "policy_read rules", "the client wrote it down", "Old handbook text " * 20, subject=PAGE),
            Answered(2, "ada", "What is the fee?", "fee", "Fee is $5.", subject="money"),
            # Exact duplicate reply on a different subject must NOT mark 'approval' covered!
            Answered(3, "ada", "What needs approval?", "approval", "Fee is $5.", subject="approval"),
            # "Don't know" reply must NOT mark 'time' covered!
            Answered(4, "ada", "What is the cutoff?", "time", "I'm not sure, ask a colleague.", subject="time"),
            Answered(5, "ada", "Any missing item rule?", "missing", "Missing items are replaced.", subject="missing"),
            Answered(6, "ada", "What about repeats?", "repeats", "Ignore duplicate events.", subject="repeats"),
        ]
        prompt = interview._what_is_open(10)
        assert "- money:" not in prompt, "fresh informative answer covers money"
        assert "- approval:" in prompt, "duplicate canned reply must NOT mark approval covered"
        assert "- time:" in prompt, "don't-know reply must NOT mark time covered"
        assert "policy_read rules" in prompt, "unchecked written policy page must be flagged"
        assert "- bo (" in prompt, "under-asked persona must be flagged"


async def test_practice_broad_search_extracts_plural_ids_and_records_mark_refusal():
    from harness.practice import _values, other_spellings, read_what_searches_find, see_the_refusals

    class StubWorld:
        def __init__(self):
            self.calls = []

        async def call(self, tool, **args):
            self.calls.append((tool, args))
            if tool == "desk_search":
                return {"ticket_ids": ["T-1", "T-2"]} if args.get("query") == "" else {"ticket_ids": []}
            if tool == "chat_post":
                if args.get("channel", "").startswith("#"):
                    from harness.world import WorldError
                    raise WorldError("chat_post: channel_unknown")
                return {"ok": True}
            return {"ok": True}

    services = [
        {"name": "desk_search", "inputSchema": {"properties": {"query": {"type": "string"}}, "required": ["query"]}},
        {"name": "chat_post", "inputSchema": {"properties": {"channel": {"type": "string"}, "text": {"type": "string"}, "idempotency_key": {"type": "string"}}, "required": ["channel", "text", "idempotency_key"]}},
    ]
    world = StubWorld()
    found = await read_what_searches_find(world, services, [])
    assert len(found) == 1 and found[0].args == {"query": ""}
    assert _values(found[0], "ticket_id") == ["T-1", "T-2"], "plural ticket_ids[] must populate singular ticket_id"

    ok_post = Sample(tool="chat_post", args={"channel": "accounts", "text": "hi"}, output={"ok": True})
    refused = await see_the_refusals(world, services, [ok_post], marked=["accounts"])
    assert any(s.tool == "chat_post" and s.args["channel"] == "#accounts" and "channel_unknown" in s.error for s in refused)
    assert other_spellings([ok_post, *refused]) == {("chat_post", "channel", "#accounts"): "accounts"}


async def test_base_retries_http_500_and_reader_degrades_model_agnostically():
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    from harness.base.reader import ModelFactReader, ModelSpec
    from harness.base.runtime import is_transient_error

    assert is_transient_error("helpdesk_get_ticket: Server returned an error response (HTTP 500)")

    seen = []

    async def chat(request: Request):
        body = await request.json()
        seen.append(body)
        if "response_format" in body:
            return JSONResponse({"error": {"message": "json_schema unsupported"}}, status_code=400)
        return JSONResponse({
            "choices": [{"finish_reason": "stop", "message": {"content": "```json\n{\"intent\": \"skip\"}\n```"}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 20},
        })

    app = Starlette(routes=[Route("/v1/chat/completions", chat, methods=["POST"])])
    async with serving(app) as url:
        reader = ModelFactReader(base_url=f"{url}/v1", api_key="k", models=(ModelSpec("local/cheap"),), pause_s=0.01)
        res = await reader.extract(
            schema_name="intent",
            schema={"type": "object", "properties": {"intent": {"type": "string"}}, "required": ["intent"], "additionalProperties": False},
            instructions="Extract intent.",
            untrusted_text="Please skip next week.",
        )
    assert res.facts == {"intent": "skip"} and res.cost_usd == 0.0
    assert "reasoning" not in seen[0] and "usage" not in seen[0], "non-OpenRouter endpoints omit OpenRouter-only keys"
    assert "response_format" not in seen[1], "HTTP 400 degrades cleanly to plain JSON"


def test_live_signals_detects_handed_to_spikes_and_deferred_handovers(tmp_path):
    steps = [
        {"step": "delivery.finished", "detail": {"status": "deferred", "summary": "handed over to ops"}},
        {"step": "delivery.finished", "detail": {"status": "deferred", "summary": "handed over to ops"}},
        {"step": "delivery.finished", "detail": {"status": "handled", "summary": "handed to customer care: unhandled_intent"}},
        {"step": "delivery.finished", "detail": {"status": "handled", "summary": "missing_subscription"}},
        {"step": "delivery.finished", "detail": {"status": "handled", "summary": "unknown_meal_price"}},
    ]
    (tmp_path / "steps-v1.jsonl").write_text("\n".join(json.dumps(s) for s in steps) + "\n")
    sig = live_signals(tmp_path)
    assert sig.deliveries_finished == 5 and sig.hand_overs == 3 and sig.deferred_handovers == 2
    assert sig.fallback_count == 5 and sig.top_summaries


async def test_transient_internal_error_short_timeout_and_401_circuit_breaker(tmp_path):
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    from harness.base.runtime import TokenExpiredError, is_transient_error
    from harness.base.world import McpWorld

    assert is_transient_error("orders_get: Internal server error")
    assert McpWorld("http://127.0.0.1:1/mcp", "tok").timeout_s == 15.0

    hits = []

    async def reject(_request):
        hits.append(1)
        return JSONResponse({"error": "expired"}, status_code=401)

    app = Starlette(routes=[Route("/mcp", reject, methods=["POST", "GET", "DELETE"])])
    async with serving(app) as url:
        world = McpWorld(f"{url}/mcp", "expired-tok", timeout_s=5.0)
        with pytest.raises(TokenExpiredError):
            await world.call("desk_get", id="1")
        assert world.token_expired is True
        hits_after_first = len(hits)
        # Second call MUST short-circuit locally without touching the server!
        with pytest.raises(TokenExpiredError):
            await world.call("desk_get", id="2")
        assert len(hits) == hits_after_first


async def test_channel_stops_on_410_and_resume_skips_old_products(tmp_path):
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    from harness.channel import Channel
    from harness.contract import Release, World as WorldAccess
    now = "2026-12-19T10:00:00Z"

    hits = []

    async def gone(_request):
        hits.append(1)
        return JSONResponse({"error": "world token expired"}, status_code=410)

    app = Starlette(routes=[Route("/deliver", gone, methods=["POST"])])
    async with serving(app) as url:
        with closing(Store(tmp_path / "h.db")) as store:
            world_info = WorldAccess(mcp_url="http://127.0.0.1:1/mcp", factory_token="f", app_token="a")
            store.add_order(run_id="r-old", order_id="o-old", kind="new_product", product_id="p-old", client_name="Old",
                            request_text="r", virtual_now=now, model_gateway=None, world=world_info)
            store.add_delivery("p-old", "req-old", "ticket.created", now, {"ticket_id": "1"})
            store.add_order(run_id="r-new", order_id="o-new", kind="new_product", product_id="p-new", client_name="New",
                            request_text="r", virtual_now=now, model_gateway=None, world=world_info)
            store.switch_live(store.order("r-new", "o-new"), Release(product_id="p-new", version="1", repo_url="r", commit_sha="c", notes=""), url)
            ch = Channel(store, answer_within_s=2.0, first_pause_s=0.01, longest_pause_s=0.02)
            try:
                ch.resume()
                assert ("p-old", "req-old") not in ch._working, "resume must not hammer old finished products"
                out = await ch.deliver("p-new", "req-1", "ticket.created", now, {"ticket_id": "1"})
                assert out["status"] == "rejected" and "expired" in out["summary"].lower()
                assert "p-new" in ch._expired_products and len(hits) == 1
            finally:
                await ch.close()


async def test_examiner_falls_back_to_openrouter_when_anthropic_runs_out_of_credit(tmp_path):
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import JSONResponse
    from starlette.routing import Route

    anthropic_hits, openrouter_hits = [], []
    suite = _suite()
    payload_json = json.dumps({"checks": [c.model_dump() for c in suite.checks]})

    async def anthropic_msg(_request: Request):
        anthropic_hits.append(1)
        return JSONResponse({"type": "error", "error": {"type": "invalid_request_error", "message": "Your credit balance is too low"}}, status_code=400)

    async def openrouter_chat(_request: Request):
        openrouter_hits.append(1)
        return JSONResponse({
            "choices": [{"finish_reason": "stop", "message": {"content": payload_json}}],
            "usage": {"prompt_tokens": 600, "completion_tokens": 400},
        })

    ant_app = Starlette(routes=[Route("/v1/messages", anthropic_msg, methods=["POST"])])
    or_app = Starlette(routes=[Route("/v1/chat/completions", openrouter_chat, methods=["POST"])])
    async with serving(ant_app) as ant_url, serving(or_app) as or_url:
        with closing(Store(tmp_path / "h.db")) as store:
            examiner = Examiner(
                upstream=Upstream(ant_url, "ant-key"),
                fallback_upstream=Upstream(f"{or_url}/v1", "or-key"),
                fallback_model="anthropic/claude-opus-5.5",
                checks_dir=tmp_path / "checks",
                stop_file=tmp_path / "STOP",
                model="claude-opus-5-5",
                builder_models=("z-ai/glm-5.3", "google/gemini-4-neon"),
                backend="anthropic",
                pause_s=0.01,
            )
            written, _ = await examiner.write_suite(
                an_order(store), mold=_mold(), conversation="words", services=SERVICES, samples=[],
            )
    assert len(anthropic_hits) == 1 and len(openrouter_hits) >= 1, "subsequent calls must stay on OpenRouter fallback without retrying empty Anthropic"
    assert examiner._use_fallback is True and len(written.checks) == 2
    assert written.examiner_model == "anthropic/claude-opus-5.5"


def test_channel_defaults_to_20s_and_caps_concurrency(tmp_path):
    from harness.channel import Channel

    with closing(Store(tmp_path / "h.db")) as store:
        ch = Channel(store)
        assert ch.answer_within_s == 20.0
        assert ch._slots._value == 4


def test_short_policy_pages_are_kept_and_stage_caps_have_headroom(tmp_path):
    from harness.pipeline import REAL_SHAPE_USD, BuildConfig
    from harness.practice import PAGE_CHARACTERS, page_text

    assert PAGE_CHARACTERS == 40
    short_page = Sample(tool="policy_read", args={"page_id": "a"}, output={"page": {"text": "We never pack an item with a declared allergen in the account."}})
    assert page_text(short_page).startswith("We never pack")
    assert REAL_SHAPE_USD == 0.75
    assert Examiner(upstream=Upstream("http://127.0.0.1:1/v1", "k"), checks_dir=tmp_path / "chk", stop_file=tmp_path / "STOP").look_usd == 0.50
    cfg = BuildConfig(products_dir=tmp_path / "p")
    assert cfg.shape_warmup_s == 90.0 and cfg.min_shape_deliveries == 12


def test_discovery_askers_prefer_neon_and_build_guide_covers_ungrounded_keys_and_id_hygiene(tmp_path):
    from harness.discovery import LIVE_ASKERS, Discovery, Interview
    from harness.models import NEON, NEON_NOT_URGENT, Purse
    from harness.mold import Answered, Service
    from harness.products import BUILD_GUIDE

    assert LIVE_ASKERS[0] == NEON_NOT_URGENT and LIVE_ASKERS[1] == NEON
    assert "`item`" in BUILD_GUIDE and "`qty`" in BUILD_GUIDE and "`lines`" in BUILD_GUIDE
    assert "raw customer message text" in BUILD_GUIDE
    assert "Never substitute one entity's ID" in BUILD_GUIDE

    with closing(Store(tmp_path / "h.db")) as store:
        run = an_order(store)
        disc = Discovery(upstream=Upstream("http://127.0.0.1:1/v1", "k"), prices=tmp_path / "p.json", keep=tmp_path / "c", stop_file=tmp_path / "STOP")
        interview = Interview(disc, run, Purse(0.5))
        interview.talk.people = {"alice": "ops"}
        interview.services = [Service(name="ops_file_weekly_report", what="File the weekly ops report")]
        interview.talk.answered = [
            Answered(1, "alice", "q1", "why", "Cutoffs are Sunday 18:00.", False, "time"),
            Answered(2, "alice", "q2", "why", "Cutoffs are Sunday 18:00.", False, "outcomes"),
        ]
        prompt = interview._what_is_open(10)
        assert "Strip the topic words" in prompt
        assert "ops_file_weekly_report" in prompt


async def test_second_look_in_place_edit_is_not_double_counted_in_state_looked(tmp_path):
    from tests.test_change import FakeGate, Workshop, _suite, call_in, open_door, until_state, writes

    red = [("It pays too much.", True)]
    base_check = _suite().checks[0]
    edited_check = base_check.model_copy(update={"title": "edited in place, same id"})
    calls = 0

    async def second_look(run, *, suite, failed, before=None, **_):
        nonlocal calls
        calls += 1
        shop.examiner.looked_at.append([*failed])
        if calls == 1:
            return suite.model_copy(update={"checks": [edited_check]}), {base_check.id: "Check edited in place."}
        return suite.model_copy(update={"checks": [_suite().checks[1]]}), {}

    async with Workshop(tmp_path, writes(2), writes(2), gate=FakeGate(red, red, red)) as shop:
        shop.examiner.second_look = second_look
        shop.examiner.checks = [base_check]
        async with open_door(tmp_path / "door", shop.pipeline) as door, call_in(door) as sim:
            await sim.call("submit_order", **shop.order())
            await until_state(sim, "live", "tool-library-build")
            assert calls == 2, "in-place check edit on attempt 1 must still allow a genuine 2nd look on attempt 2"





