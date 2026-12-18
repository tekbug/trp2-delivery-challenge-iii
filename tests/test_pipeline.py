import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx2
import pytest

from harness import stages as stages_mod
from harness.deploy import DeployError, ProcessManager
from harness.discovery import Discovery
from harness.models import Upstream
from harness.mold import Mold, Service, Statement
from harness.orders import OrderRun
from harness.pipeline import BuildConfig, BuildPipeline
from harness.products import base_digest, prepare_product_repo, verify_product_tests
from harness.serve import serving
from harness.stages import RAN_OUT, AgentStage
from harness.store import Caps, StageWork
from tests.conftest import NOW, call_in, open_door, order, until_state
from tests.fake_models import FakeMind
from tests.test_discovery import ENOUGH, NO_CHANGES, ROUND, WHOLE
from twin.desk import Desk, Seed
from twin.scenario import Person, Scenario
from twin.server import World
from twin.world import SmallWorld

pytestmark = pytest.mark.anyio
ROOT = Path(__file__).resolve().parent.parent
PRICES = ROOT / "router" / "prices.json"
FACTORY, APP = "factory-token-34", "app-token-34"
REQUEST = "We lend tools to members. Late tools cost money."
LIBRARY = Scenario(
    name="tool-library", client_name="Tool Library", request_text=REQUEST,
    starts_at=datetime(2026, 12, 18, 9, tzinfo=UTC), orders=(), cases=(),
    returns_days_ago={}, practice=Seed([], [], {}), deadline_s=10,
    people=(
        Person("ada", "Ada", "manager", ((r"late", "L1: a late tool costs $2 a day. The first day late is free."),)),
        Person("bo", "Bo", "workshop", ((r"broken", "L2: a broken tool is never charged to the member."),)),
    ),
)

WORKING_APP = """from base import DeliveryContext, Reply, action_key


async def handle(ctx: DeliveryContext) -> Reply:
    if ctx.kind == "save":
        ctx.save_state("pending", ctx.payload["id"], {"note": ctx.payload["note"]})
        return Reply("deferred", f"saved by v{ctx.version}")
    if ctx.kind == "finish":
        saved = ctx.load_state("pending", ctx.payload["id"])
        return Reply("handled", f"{saved.value['note']} from v{saved.policy_version} finished by v{ctx.version}")
    view = await ctx.read("view")
    return Reply("handled", f"v{ctx.version} saw {view['virtual_now']}")
"""

WORKING_TEST = """import tempfile
import unittest
from pathlib import Path

from base import FakeWorld, ProductRuntime, ProductStore, Reply
from app import handle


class AppTests(unittest.IsolatedAsyncioTestCase):
    async def test_reads_world_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProductStore(Path(tmp) / "p.db")
            world = FakeWorld({"view": lambda: {"virtual_now": "2026-12-18T09:00:00Z"}})
            rt = ProductRuntime(handler=handle, store=store, world=world, version="1")
            reply = await rt.deliver("r-1", "work.created", "2026-12-18T09:00:00Z", {})
            self.assertEqual(reply, Reply("handled", "v1 saw 2026-12-18T09:00:00Z"))
            store.close()
"""

FAILING_TEST = """import unittest


class BrokenTests(unittest.TestCase):
    def test_fails(self):
        self.assertEqual(1, 2)
"""

EMPTY_TEST = """import unittest


class SkippedOnlyTests(unittest.TestCase):
    @unittest.skip("not implemented")
    def test_skipped(self):
        pass
"""


def _sample_mold() -> Mold:
    return Mold(
        product_id="p-1", client_name="Tool Library", version=1, order_id="order-1",
        purpose="Lending tools.",
        statements=[Statement(id="M1", kind="rule", name="L1", text="Late fee is $2/day.", said=[], why="Default.")],
        services=[Service(name="view", what="View the world.")],
        unused=[],
    )


def _git(folder: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, check=True).stdout.strip()


def test_prepare_product_repo_base_digest_and_verify_tests(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    sha = prepare_product_repo(repo, mold=_sample_mold(), services=[{"name": "view", "description": "View"}])
    assert len(sha) == 40
    assert (repo / "base" / "runtime.py").is_file()
    assert (repo / "MOLD.md").is_file() and (repo / "mold.json").is_file()
    assert json.loads((repo / "services.json").read_text()) == [{"name": "view", "description": "View"}]
    assert (repo / "BUILD_GUIDE.md").is_file()

    before = base_digest(repo)
    assert before
    (repo / "base" / "extra.py").write_text("x = 1\n")
    assert base_digest(repo) != before
    (repo / "base" / "extra.py").unlink()
    assert base_digest(repo) == before

    (repo / "base" / "__pycache__").mkdir()
    (repo / "base" / "__pycache__" / "runtime.cpython-312.pyc").write_bytes(b"compiled")
    assert subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout == "", "the next version must not run this one's compiled code"

    (repo / "app.py").write_text(WORKING_APP)
    (repo / "tests" / "test_app.py").write_text(WORKING_TEST)
    ok, msg = verify_product_tests(repo)
    assert ok and "1 tests passed" in msg, msg

    (repo / "tests" / "test_app.py").write_text(FAILING_TEST)
    ok, msg = verify_product_tests(repo)
    assert not ok and "failed" in msg

    (repo / "tests" / "test_app.py").write_text(EMPTY_TEST)
    ok, msg = verify_product_tests(repo)
    assert not ok and "no passing test" in msg

    # Verify host secrets do not leak into product unit tests.
    monkeypatch.setenv("OPEN_ROUTER_API_KEY", "secret-must-not-leak")
    (repo / "tests" / "test_app.py").write_text(
        "import os, unittest\n"
        "class EnvTest(unittest.TestCase):\n"
        "    def test_no_secret(self):\n"
        "        self.assertNotIn('OPEN_ROUTER_API_KEY', os.environ)\n"
    )
    ok, msg = verify_product_tests(repo)
    assert ok, msg


async def test_process_manager_starts_health_checks_shares_db_across_versions_and_fails_on_broken_app(tmp_path):
    repo = tmp_path / "repo"
    prepare_product_repo(repo, mold=_sample_mold(), services=[])
    (repo / "app.py").write_text(WORKING_APP)
    world_server = SmallWorld(FACTORY, APP)
    deployer = ProcessManager(tmp_path / "products")
    try:
        async with serving(world_server.app) as world_url:
            v1 = await deployer.start(product_id="p-1", version="1", repo_path=repo,
                                      world_mcp_url=f"{world_url}/mcp", app_token=APP)
            v2 = await deployer.start(product_id="p-1", version="2", repo_path=repo,
                                      world_mcp_url=f"{world_url}/mcp", app_token=APP)
            assert v1.db_path == v2.db_path
            async with httpx2.AsyncClient() as http:
                r1 = await http.post(f"{v1.url}/deliver", json={
                    "request_id": "req-1", "kind": "save", "virtual_now": NOW, "payload": {"id": "A1", "note": "hello"},
                })
                assert r1.status_code == 200 and r1.json() == {"status": "deferred", "summary": "saved by v1"}
                r2 = await http.post(f"{v2.url}/deliver", json={
                    "request_id": "req-2", "kind": "finish", "virtual_now": NOW, "payload": {"id": "A1"},
                })
                assert r2.status_code == 200 and r2.json() == {"status": "handled", "summary": "hello from v1 finished by v2"}

            await deployer.retire_other_versions("p-1", keep_version="2")
            assert deployer.deployment("p-1", "1") is None
            assert deployer.deployment("p-1", "2") is not None

            broken = tmp_path / "broken_repo"
            prepare_product_repo(broken, mold=_sample_mold(), services=[])
            (broken / "app.py").write_text("this is invalid python syntax (\n")
            with pytest.raises(DeployError, match="exited"):
                await deployer.start(product_id="p-bad", version="1", repo_path=broken,
                                     world_mcp_url=f"{world_url}/mcp", app_token=APP, ready_timeout_s=5.0)

            unhealthy = tmp_path / "unhealthy_repo"
            prepare_product_repo(unhealthy, mold=_sample_mold(), services=[])
            (unhealthy / "app.py").write_text(WORKING_APP)
            (unhealthy / "base" / "server.py").write_text(
                (unhealthy / "base" / "server.py").read_text().replace("status_code=200 if ok else 503", "status_code=503")
            )
            with pytest.raises(DeployError, match="HTTP 503"):
                await deployer.start(product_id="p-unhealthy", version="1", repo_path=unhealthy,
                                     world_mcp_url=f"{world_url}/mcp", app_token=APP, ready_timeout_s=5.0)
    finally:
        await deployer.close()


class ScriptedStageRunner:
    def __init__(self, actions):
        self._actions = list(actions)
        self.calls: list[AgentStage] = []

    async def run(self, run: OrderRun, stage: AgentStage, product: Path) -> StageWork:
        self.calls.append(stage)
        action = self._actions.pop(0)
        with run.stage(stage.name, harness="pi-fake", model="router/auto", most_usd=stage.most_usd) as work:
            action(product, work)
            if work.outcome == "passed" or work.note.startswith(RAN_OUT):
                _git(product, "add", "-A")
                if _git(product, "status", "--porcelain"):
                    _git(product, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", stage.name)
                work.commit_sha = _git(product, "rev-parse", "HEAD")
        return work


async def test_build_pipeline_discovers_builds_starts_and_serves_live_delivery(tmp_path):
    mind = FakeMind({"NextQuestions": [ROUND, ENOUGH], "Draft": [WHOLE], "Corrections": [NO_CHANGES]})
    world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
    world.order_id = "tool-library-build"
    deployer = ProcessManager(tmp_path / "products")

    def write_working_app(product: Path, work: StageWork) -> None:
        (product / "app.py").write_text(WORKING_APP)
        (product / "tests" / "test_app.py").write_text(WORKING_TEST)
        work.outcome, work.cost_usd, work.tokens_in, work.tokens_out = "passed", 0.14, 1000, 300

    stages = ScriptedStageRunner([write_working_app])
    try:
        async with serving(world.app) as world_url, serving(mind.app) as mind_url:
            discovery = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES,
                                  keep=tmp_path / "conversations", stop_file=tmp_path / "STOP", pause_s=0.01)
            pipeline = BuildPipeline(
                discovery=discovery, stages=stages, deployer=deployer, stop_file=tmp_path / "STOP",
                config=BuildConfig(products_dir=tmp_path / "repos", build_usd=0.50),
            )
            async with open_door(tmp_path / "door", pipeline) as door, call_in(door) as sim:
                submitted = await sim.call("submit_order", **order(
                    order_id="tool-library-build", client_name="Tool Library", request_text=REQUEST,
                    world={"mcp_url": f"{world_url}/mcp", "factory_token": FACTORY, "app_token": APP},
                ))
                pid = submitted["product_id"]
                status = await until_state(sim, "live", "tool-library-build")
                assert status["release"] == "1"
                assert world.built.is_set() and world.release is not None

                # Live delivery reaches the newly built & started standalone process!
                delivered = await sim.call("deliver", product_id=pid, request_id="live-1", kind="work.created",
                                           virtual_now=NOW, payload={})
                assert delivered["status"] == "handled"
                assert delivered["served_by_version"] == "1"
                assert "v1 saw" in delivered["summary"]

                # Costs for both discovery and build are recorded in the store under $1.
                recorded = door.store.stages("run-1")
                assert [s["stage"] for s in recorded] == ["discovery", "build"]
                assert all(s["outcome"] == "passed" for s in recorded)
                assert sum(s["cost_usd"] for s in recorded) < 1.0

                # Conversation and mold were saved, and services.json excluded factory-only tools.
                assert (tmp_path / "conversations" / pid / "tool-library-build" / "conversation.md").is_file()
                service_names = {t["name"] for t in json.loads((tmp_path / "repos" / pid / "services.json").read_text())}
                assert {"view", "ask_person", "mark_build_complete"}.isdisjoint(service_names)
    finally:
        mind.released.set()
        await deployer.close()


async def test_build_pipeline_retries_failed_tests_within_build_budget_and_rejects_tampered_base(tmp_path):
    mind = FakeMind({"NextQuestions": [ROUND, ENOUGH], "Draft": [WHOLE], "Corrections": [NO_CHANGES]})
    world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
    world.order_id = "tool-library-build"
    deployer = ProcessManager(tmp_path / "products")

    def first_fails_tests(product: Path, work: StageWork) -> None:
        (product / "app.py").write_text(WORKING_APP)
        (product / "tests" / "test_app.py").write_text(FAILING_TEST)
        work.outcome, work.cost_usd = "passed", 0.20

    def second_fixes_tests(product: Path, work: StageWork) -> None:
        (product / "tests" / "test_app.py").write_text(WORKING_TEST)
        work.outcome, work.cost_usd = "passed", 0.12

    stages = ScriptedStageRunner([first_fails_tests, second_fixes_tests])
    try:
        async with serving(world.app) as world_url, serving(mind.app) as mind_url:
            discovery = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES,
                                  keep=tmp_path / "conversations", stop_file=tmp_path / "STOP", pause_s=0.01)
            pipeline = BuildPipeline(
                discovery=discovery, stages=stages, deployer=deployer, stop_file=tmp_path / "STOP",
                config=BuildConfig(products_dir=tmp_path / "repos", build_usd=0.50, max_build_attempts=2),
            )
            async with open_door(tmp_path / "door", pipeline, caps=Caps(order_usd=0.60)) as door, call_in(door) as sim:
                await sim.call("submit_order", **order(
                    order_id="tool-library-build", client_name="Tool Library", request_text=REQUEST,
                    world={"mcp_url": f"{world_url}/mcp", "factory_token": FACTORY, "app_token": APP},
                ))
                await until_state(sim, "live", "tool-library-build")
                assert len(stages.calls) == 2
                assert stages.calls[0].most_usd == pytest.approx(0.50)
                spent = door.store.stages("run-1")[0]["cost_usd"] + 0.20
                assert stages.calls[1].most_usd == pytest.approx(0.60 - spent), "all that the order has left, and no more"
                assert "previous attempt's tests failed" in stages.calls[1].prompt
    finally:
        mind.released.set()
        await deployer.close()

    # Now verify tampering with base/ fails the order cleanly.
    mind2 = FakeMind({"NextQuestions": [ROUND, ENOUGH], "Draft": [WHOLE], "Corrections": [NO_CHANGES]})
    world2 = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
    world2.order_id = "tool-library-build"
    deployer2 = ProcessManager(tmp_path / "products2")

    def tamper_base(product: Path, work: StageWork) -> None:
        (product / "base" / "runtime.py").write_text("# tampered\n")
        (product / "app.py").write_text(WORKING_APP)
        (product / "tests" / "test_app.py").write_text(WORKING_TEST)
        work.outcome, work.cost_usd = "passed", 0.10

    try:
        async with serving(world2.app) as world_url, serving(mind2.app) as mind_url:
            discovery = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES,
                                  keep=tmp_path / "conversations2", stop_file=tmp_path / "STOP", pause_s=0.01)
            pipeline = BuildPipeline(
                discovery=discovery, stages=ScriptedStageRunner([tamper_base]), deployer=deployer2,
                stop_file=tmp_path / "STOP", config=BuildConfig(products_dir=tmp_path / "repos2"),
            )
            async with open_door(tmp_path / "door2", pipeline) as door, call_in(door) as sim:
                await sim.call("submit_order", **order(
                    order_id="tool-library-build", client_name="Tool Library", request_text=REQUEST,
                    world={"mcp_url": f"{world_url}/mcp", "factory_token": FACTORY, "app_token": APP},
                ))
                failed = await until_state(sim, "failed", "tool-library-build")
                assert "modified files inside base/" in failed["note"]
                assert not world2.built.is_set()
    finally:
        mind2.released.set()
        await deployer2.close()


SPILLS_ITS_ENVIRONMENT = """import os
from base import DeliveryContext, Reply


async def handle(ctx: DeliveryContext) -> Reply:
    print("x" * 300_000, flush=True)
    return Reply("handled", ",".join(sorted(os.environ)))
"""


async def test_the_product_never_sees_the_harness_keys_and_may_print_as_much_as_it_likes(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "secret-must-not-leak")
    monkeypatch.setenv("SIMHOURS_RELAY_KEY", "secret-must-not-leak")
    repo = tmp_path / "repo"
    prepare_product_repo(repo, mold=_sample_mold(), services=[])
    (repo / "app.py").write_text(SPILLS_ITS_ENVIRONMENT)
    manager = ProcessManager(tmp_path / "products")
    try:
        live = await manager.start(product_id="p", version="1", repo_path=repo, world_mcp_url="http://127.0.0.1:9/mcp", app_token="t")
        async with httpx2.AsyncClient(timeout=10) as http:
            for n in range(3):
                said = (await http.post(f"{live.url}/deliver", json={"request_id": f"r{n}", "kind": "k", "virtual_now": NOW, "payload": {}})).json()
        assert "APP_TOKEN" in said["summary"] and "ANTHROPIC" not in said["summary"] and "SIMHOURS" not in said["summary"]
    finally:
        await manager.close()


async def test_the_build_gets_only_what_is_left_of_the_order(tmp_path):
    mind = FakeMind({"NextQuestions": [ROUND, ENOUGH], "Draft": [WHOLE], "Corrections": [NO_CHANGES]})
    world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
    world.order_id = "tool-library-build"
    deployer = ProcessManager(tmp_path / "products")

    def works(product: Path, work: StageWork) -> None:
        (product / "app.py").write_text(WORKING_APP)
        (product / "tests" / "test_app.py").write_text(WORKING_TEST)
        work.outcome, work.cost_usd = "passed", 0.10

    stages = ScriptedStageRunner([works])
    try:
        async with serving(world.app) as world_url, serving(mind.app) as mind_url:
            discovery = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES, keep=tmp_path / "c", stop_file=tmp_path / "STOP", pause_s=0.01)
            pipeline = BuildPipeline(discovery=discovery, stages=stages, deployer=deployer, stop_file=tmp_path / "STOP",
                                     config=BuildConfig(products_dir=tmp_path / "repos", build_usd=0.50))
            async with open_door(tmp_path / "door", pipeline, caps=Caps(order_usd=0.40)) as door, call_in(door) as sim:
                await sim.call("submit_order", **order(order_id="tool-library-build", client_name="Tool Library", request_text=REQUEST,
                                                       world={"mcp_url": f"{world_url}/mcp", "factory_token": FACTORY, "app_token": APP}))
                await until_state(sim, "live", "tool-library-build")
                spent = door.store.stages("run-1")[0]["cost_usd"]
                assert stages.calls[0].most_usd == pytest.approx(0.40 - spent)
    finally:
        mind.released.set()
        await deployer.close()


async def test_f17_cleanup_leftover_boxes_removes_containers_and_networks(monkeypatch):
    calls: list[tuple[str, ...]] = []

    async def fake_docker(*args: str, check: bool = True, env=None) -> str:
        calls.append(args)
        if args[0] == "ps":
            return "cid-1\ncid-2\n"
        if args[:2] == ("network", "ls"):
            return "net-1\n"
        return ""

    monkeypatch.setattr(stages_mod, "_docker", fake_docker)
    removed = await stages_mod.cleanup_leftover_boxes("vdh-")
    assert removed == ["cid-1", "cid-2", "net-1"]
    assert ("rm", "-f", "cid-1", "cid-2") in calls
    assert ("network", "rm", "net-1") in calls


async def test_f18_discovery_flags_subjects_asked_of_only_one_person(tmp_path):
    round1 = {"questions": [{"subject": "writing", "persona_id": "ada", "question": "How are replies signed?", "why": "tone"}], "enough": False}
    mind = FakeMind({"NextQuestions": [round1, ENOUGH], "Draft": [WHOLE], "Corrections": [NO_CHANGES]})
    world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
    world.order_id = "order-1"
    from harness.store import Caps, Store
    from harness.contract import World as WorldAccess

    store = Store(tmp_path / "h.db")
    try:
        async with serving(world.app) as world_url, serving(mind.app) as mind_url:
            store.add_order(run_id="r", order_id="order-1", kind="new_product", product_id="tool-library",
                            client_name="Tool Library", request_text=REQUEST, virtual_now=NOW, model_gateway=None,
                            world=WorldAccess(mcp_url=f"{world_url}/mcp", factory_token=FACTORY, app_token=APP))
            d = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES,
                          keep=tmp_path / "conv", stop_file=tmp_path / "STOP", pause_s=0.01)
            await d.run(OrderRun(store.order("r", "order-1"), store, Caps()))
    finally:
        mind.released.set()
        store.close()
    prompts = mind.prompts("NextQuestions")
    assert len(prompts) >= 2
    assert "Only one person was asked about these subjects" in prompts[1]
    assert "writing (only asked ada)" in prompts[1]


class RunsDryFirst(ScriptedStageRunner):
    async def run(self, run: OrderRun, stage: AgentStage, product: Path) -> StageWork:
        if self.calls:
            return await super().run(run, stage, product)
        self.calls.append(stage)
        with run.stage(stage.name, harness="pi-fake", model="router/auto", most_usd=stage.most_usd) as work:
            work.outcome, work.note, work.cost_usd = "failed", f"{RAN_OUT} of $0.50 after spending $0.3700", 0.37
        return work


async def test_a_build_that_runs_dry_is_tried_again_while_the_order_can_pay(tmp_path):
    for cap, ends in ((1.5, "live"), (0.6, "failed")):
        here = tmp_path / ends
        mind = FakeMind({"NextQuestions": [ROUND, ENOUGH], "Draft": [WHOLE], "Corrections": [NO_CHANGES]})
        world = World(LIBRARY, Desk(Seed([], [], {})), Desk(Seed([], [], {})), FACTORY, APP)
        world.order_id = "tool-library-build"
        deployer, stages = ProcessManager(here / "products"), RunsDryFirst([_write_working_app])
        try:
            async with serving(world.app) as world_url, serving(mind.app) as mind_url:
                discovery = Discovery(upstream=Upstream(f"{mind_url}/v1", "k"), prices=PRICES, keep=here / "conversations", stop_file=here / "STOP", pause_s=0.01)
                pipeline = BuildPipeline(discovery=discovery, stages=stages, deployer=deployer, stop_file=here / "STOP", config=BuildConfig(products_dir=here / "repos"))
                async with open_door(here / "door", pipeline, caps=Caps(order_usd=cap)) as door, call_in(door) as sim:
                    await sim.call("submit_order", **order(order_id="tool-library-build", client_name="Tool Library", request_text=REQUEST,
                                                          world={"mcp_url": f"{world_url}/mcp", "factory_token": FACTORY, "app_token": APP}))
                    await until_state(sim, ends, "tool-library-build")
                    assert len(stages.calls) == (2 if ends == "live" else 1)
        finally:
            mind.released.set()
            await deployer.close()


def _write_working_app(product: Path, work: StageWork) -> None:
    (product / "app.py").write_text(WORKING_APP)
    (product / "tests" / "test_app.py").write_text(WORKING_TEST)
    work.outcome, work.cost_usd = "passed", 0.14
