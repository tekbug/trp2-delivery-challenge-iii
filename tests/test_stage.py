import asyncio
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from harness import stages
from harness.contract import World
from harness.memory import ModelMemory
from harness.orders import OrderRun
from harness.serve import serving
from harness.stages import IMAGE, AgentStage, Evidence, StageRunner, Upstream, judge
from harness.store import Caps, Store
from tests.conftest import NOW, WORLD
from tests.fake_models import FakeModels

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("z-ai/glm-5.3", "z-ai/glm-5.3:free", "google/gemini-4-neon")
KEY = "upstream-key-the-builder-must-never-see"
WRITE = ("write", {"path": "add.mjs", "content": "export const add = (a, b) => a + b;\n"})
LOOK = ("bash", {"command": "ls"})


def has_docker() -> bool:
    return bool(shutil.which("docker")) and subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode == 0


# Inside the sandbox's own image there is no Docker, and the builder is another user. `sandbox/check.sh` runs these tests there.
IN_THE_SANDBOX = not shutil.which("docker") and bool(shutil.which("pi")) and os.geteuid() == 0
needs_docker = pytest.mark.skipif(not has_docker(), reason=f"needs Docker and the {IMAGE} image")
needs_a_box = pytest.mark.skipif(not has_docker() and not IN_THE_SANDBOX, reason="needs Docker, or the sandbox's image")
needs_the_sandbox = pytest.mark.skipif(not IN_THE_SANDBOX, reason="only in the sandbox's image")


def said(stop: str = "stop", error: str = "") -> list[dict]:
    return [{"role": "assistant", "stopReason": stop, "errorMessage": error}]


def test_a_stage_passes_only_with_a_normal_end_and_a_change():
    assert judge("finished", Evidence([{"status": 200, "usd": 0.01}], said(), [], True), 0.5) == ("passed", "")
    assert judge("finished", Evidence([], said(), [], False), 0.5) == ("failed", "the agent changed nothing")
    assert judge("finished", Evidence([], [], [], True), 0.5) == ("failed", "the agent said nothing")


def test_pi_reporting_success_after_a_failed_call_is_a_failed_stage():
    outcome, note = judge("finished", Evidence([], said("error", "400 invalid request"), [], True), 0.5)
    assert outcome == "failed" and "error" in note and "400 invalid request" in note


def test_a_stage_stopped_for_money_failed_even_if_it_changed_things():
    for evidence in (Evidence([{"status": 200, "usd": 0.6}, {"status": 402, "usd": 0}], said(), [], True),
                     Evidence([], said(), [{"kind": "stopped", "by": "LIMIT-COST-CEILING"}], True)):
        outcome, note = judge("finished", evidence, 0.5)
        assert outcome == "failed" and note.startswith("reached its share of $0.50")


def test_a_stage_that_did_not_finish_failed_whatever_it_left():
    assert judge("ran past its 6 seconds", Evidence([], said(), [], True), 0.5) == ("failed", "ran past its 6 seconds")


async def run_stage(tmp_path: Path, fake: FakeModels, *, most_usd: float = 0.5, seconds: int = 120, stop_after_s: float | None = None, quiet_s: float = 60,
                    is_off=lambda: False):
    product = tmp_path / "product"
    product.mkdir()
    (product / "add.mjs").write_text("export const add = () => 0;\n")
    subprocess.run("git init -q && git add -A && git -c user.name=t -c user.email=t@t commit -qm start", shell=True, cwd=product, check=True)
    store = Store(tmp_path / "harness.db", tmp_path / "traces")
    store.add_order(run_id="run-1", order_id="order-1", kind="new_product", product_id="p-1", client_name="A client",
                    request_text="An app.", world=World.model_validate(WORLD), virtual_now=NOW, model_gateway=None)
    run = OrderRun(store.order("run-1", "order-1"), store, Caps())
    async with serving(fake.app) as url:
        runner = StageRunner(router=ROOT / "router", upstream=Upstream((url if IN_THE_SANDBOX else url.replace("127.0.0.1", "host.docker.internal")) + "/v1", KEY),
                             memory=ModelMemory(tmp_path / "models.jsonl", [f"openrouter/{m}" for m in MODELS]), keep=tmp_path / "keep",
                             stop_file=tmp_path / "STOP", poll_s=0.2, quiet_s=quiet_s, image="" if IN_THE_SANDBOX else IMAGE)
        if stop_after_s is not None:
            asyncio.get_running_loop().call_later(stop_after_s, (tmp_path / "STOP").touch)
        try:
            work = await runner.run(run, AgentStage("build", "Make add() return the sum.", most_usd, MODELS, seconds=seconds, is_off=is_off), product)
        finally:
            fake.released.set()
    kept = next((tmp_path / "keep" / "p-1").iterdir(), None) if (tmp_path / "keep" / "p-1").exists() else None
    return work, store.stages("run-1"), product, kept, runner


def git(product: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=product, capture_output=True, text=True, check=True).stdout.strip()


@needs_a_box
@pytest.mark.anyio
async def test_a_good_stage_passes_is_committed_and_costs_what_the_gateway_counted(tmp_path):
    fake = FakeModels([WRITE])
    work, stages, product, kept, _ = await run_stage(tmp_path, fake)
    assert (work.outcome, work.note) == ("passed", ""), work.note
    assert "a + b" in git(product, "show", "HEAD:add.mjs") and git(product, "status", "--porcelain") == ""
    assert stages[0]["outcome"] == "passed" and stages[0]["commit_sha"] == git(product, "rev-parse", "HEAD")
    assert stages[0]["cost_usd"] == pytest.approx(fake.cost * len(fake.asked))
    assert set(fake.asked) <= {*MODELS}
    assert all(KEY not in f.read_text() for f in kept.iterdir())


@needs_a_box
@pytest.mark.anyio
async def test_a_failed_call_fails_the_stage_and_undoes_its_change_though_pi_exits_0(tmp_path):
    work, stages, product, kept, _ = await run_stage(tmp_path, FakeModels([WRITE], fail_with=400, fail_after_calls=2))
    assert work.outcome == "failed" and "ended with error" in work.note, work.note
    assert json.loads((kept / "result.json").read_text())["pi_exit"] == "0"
    assert "a + b" in (kept / "product.diff").read_text(), "the change was made, then the call failed"
    assert (product / "add.mjs").read_text() == "export const add = () => 0;\n" and git(product, "status", "--porcelain") == ""
    assert stages[0]["outcome"] == "failed"


@needs_a_box
@pytest.mark.anyio
async def test_the_gateway_stops_a_stage_at_its_share(tmp_path):
    fake = FakeModels([LOOK] * 6 + [WRITE], cost=0.3)
    work, stages, product, _, _ = await run_stage(tmp_path, fake, most_usd=0.5)
    assert work.outcome == "failed" and work.note.startswith("reached its share of $0.50"), work.note
    assert len(fake.asked) == 2, "the gateway refuses every call once the share is spent"
    assert stages[0]["cost_usd"] == pytest.approx(0.6)
    assert (product / "add.mjs").read_text() == "export const add = () => 0;\n"


@needs_a_box
@pytest.mark.anyio
async def test_what_a_stage_made_before_its_money_ran_out_is_kept_for_the_gate(tmp_path):
    work, stages, product, _, _ = await run_stage(tmp_path, FakeModels([WRITE], cost=0.3), most_usd=0.5)
    assert work.outcome == "failed" and work.note.startswith("reached its share"), work.note
    assert work.commit_sha == git(product, "rev-parse", "HEAD") and "a + b" in (product / "add.mjs").read_text()
    assert stages[0]["outcome"] == "failed", "the record still says that it did not finish"


@needs_docker
@pytest.mark.anyio
async def test_a_stage_that_hangs_is_stopped_and_its_containers_removed(tmp_path):
    work, _, _, kept, _ = await run_stage(tmp_path, FakeModels([WRITE], hang=True), seconds=8)
    assert (work.outcome, work.note) == ("failed", "ran past its 8 seconds")
    box = json.loads((kept / "result.json").read_text())["box"]
    for kind in ("ps -a", "network ls"):
        assert subprocess.run(["docker", *kind.split(), "-q", "--filter", f"name={box}"], capture_output=True, text=True).stdout.split() == []


@needs_a_box
@pytest.mark.anyio
async def test_a_model_that_goes_quiet_halfway_is_cut_off_paid_for_and_asked_again(tmp_path):
    fake = FakeModels([WRITE], goes_quiet_in=(1, 2))
    work, stages, product, kept, _ = await run_stage(tmp_path, fake, seconds=60, quiet_s=2)
    calls = [json.loads(line) for line in (kept / "gateway.jsonl").read_text().splitlines()]
    assert work.outcome == "passed", f"{work.note} {calls}"
    assert "a + b" in (product / "add.mjs").read_text()
    assert [c["status"] for c in calls[:3]] == ["quiet", "quiet", 200] and all(2 <= c["seconds"] < 5 for c in calls[:2])
    paid, free = calls[0], calls[1]
    assert free["usd"] == 0 and free["model"].endswith(":free") and paid["usd"] > 0, "we pay for what it had read and said"
    assert stages[0]["cost_usd"] == pytest.approx(paid["usd"] + fake.cost * (len(fake.asked) - 2), abs=1e-5)


@needs_a_box
@pytest.mark.anyio
async def test_a_stage_is_called_off_when_its_work_can_no_longer_be_used(tmp_path):
    since = time.monotonic()
    work, _, _, kept, _ = await run_stage(tmp_path, FakeModels([WRITE], hang=True), seconds=60, is_off=lambda: time.monotonic() - since > 3)
    assert work.outcome == "failed" and work.note.startswith("called off") and json.loads((kept / "result.json").read_text())["seconds"] < 20


@needs_a_box
@pytest.mark.anyio
async def test_a_person_can_stop_a_stage_halfway_and_no_new_one_starts(tmp_path):
    work, stages, _, _, runner = await run_stage(tmp_path, FakeModels([WRITE], hang=True), stop_after_s=4)
    assert (work.outcome, work.note) == ("failed", "stopped by a person")
    store = Store(tmp_path / "harness.db")
    again = await runner.run(OrderRun(store.order("run-1", "order-1"), store, Caps()), AgentStage("build", "Again.", 0.2, MODELS), tmp_path / "product")
    assert (again.outcome, again.note, again.cost_usd) == ("failed", "stopped by a person before it began", 0.0)


@needs_docker
@pytest.mark.anyio
async def test_the_builder_reaches_only_the_gateway_and_never_holds_the_key(tmp_path):
    fake = FakeModels()
    probe = ("bash", {"command": "node -e '" + """
const t = async (u) => { try { await fetch(u, { signal: AbortSignal.timeout(3000) }); return "reached"; } catch { return "blocked"; } };
(async () => require("fs").writeFileSync("/work/reach.json", JSON.stringify({
  gateway: await t("http://gateway:8080/"), host: await t(process.env.HOST_URL), internet: await t("https://openrouter.ai/"),
  other_model: (await fetch("http://gateway:8080/v1/chat/completions", { method: "POST", body: JSON.stringify({ model: "anthropic/claude-opus-5.5", messages: [] }) })).status,
  key: Object.values(process.env).some((v) => v.includes("upstream-key")) })))();""" + "'"})
    fake.steps = [probe, WRITE]
    listening = FakeModels()
    async with serving(listening.app) as url:
        probe[1]["command"] = probe[1]["command"].replace("process.env.HOST_URL", json.dumps(url.replace("127.0.0.1", "host.docker.internal")))
        work, _, product, _, _ = await run_stage(tmp_path, fake)
    assert listening.asked == []
    assert work.outcome == "passed", work.note
    assert json.loads(git(product, "show", "HEAD:reach.json")) == {"gateway": "reached", "host": "blocked", "internet": "blocked", "other_model": 403, "key": False}


@needs_the_sandbox
@pytest.mark.anyio
async def test_without_docker_the_builder_cannot_read_what_is_ours(tmp_path):
    secret = tmp_path / "checks" / "checks.json"
    secret.parent.mkdir(mode=0o700)
    secret.write_text("a hidden check")
    look = f"""(id -un; cat {secret}; cat /proc/*/environ | tr '\\0' '\\n' | grep {KEY}; cat /app/harness/judge.py; ls {tmp_path}) > seen.txt 2>/dev/null; ln -s {secret} stolen.txt; true"""
    work, _, product, _, _ = await run_stage(tmp_path, FakeModels([("bash", {"command": look}), WRITE]))
    assert work.outcome == "passed", work.note
    assert (product / "seen.txt").read_text() == "builder\n" and not (product / "stolen.txt").exists()


@needs_a_box
@pytest.mark.anyio
async def test_a_box_ends_by_itself_when_nobody_stops_it(tmp_path, monkeypatch):
    monkeypatch.setattr(stages, "LEEWAY_S", 2)

    async def nobody_watching(self, ends, *_):
        started = time.monotonic()
        try:
            async with asyncio.timeout(30):
                await ends
        except TimeoutError:
            return "still running after 30 seconds"
        return f"ended by itself after {time.monotonic() - started:.0f} seconds"

    monkeypatch.setattr(StageRunner, "_watch", nobody_watching)
    work, _, _, _, _ = await run_stage(tmp_path, FakeModels([WRITE], hang=True), seconds=3)
    assert work.outcome == "failed" and work.note.startswith("ended by itself"), work.note
