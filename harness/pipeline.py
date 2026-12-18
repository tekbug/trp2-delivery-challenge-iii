import asyncio
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from functools import partial
from pathlib import Path
from typing import Any

import httpx2

from .change import Amendment
from .contract import Release, for_the_world
from .deploy import DeployError, ProcessManager
from .discovery import FACTORY_ONLY, Discovery
from .gate import CheckOutcome, GateReport, ReleaseGate, sanitize_symptoms
from .home import Home, OrderHome
from .judge import OF_THE_HARNESS, CheckSuite, Examiner, assert_disjoint_models, news_that_no_rule_speaks_of
from .mold import Conversation, Mold
from .orders import OrderRun, causes, without_secrets
from .practice import Practice, Sample
from .products import base_digest, export_version, prepare_product_repo, verify_product_tests
from .stages import RAN_OUT, STOPPED_BY_A_PERSON, AgentStage, StageRunner
from .store import Order, Store
from .world import entering

DEFAULT_BUILD_MODELS = ("z-ai/glm-5.3:free", "z-ai/glm-5.3", "google/gemini-4-neon")
DEFAULT_LIVE_MODELS = ("z-ai/glm-5.3@z-ai", "google/gemini-4-neon@google-ai-studio+google-vertex/global")

MOST_IN_NOTES = 1800
MOST_LOOKED_AT = 5
LOOKS_A_CHECK = 2  # Once before the first repair, and once more when a repair that was told what to do did not fix it (E025, third run)
ENOUGH_TO_BUILD_AGAIN = 0.25

BUILD_PROMPT = """Build the client's application in this repository.

1. Read `BUILD_GUIDE.md`, `MOLD.md`, `mold.json`, `services.json`, `samples.json`, `words.json`, and `base/__init__.py` (plus `base/runtime.py` and `base/testing.py`).
2. Do NOT modify any file inside `base/`.
3. Implement the client's deterministic rules in `rules.py` and wire `app.py` (`async def handle(ctx: DeliveryContext) -> Reply`, and `hand_over` as `BUILD_GUIDE.md` describes it) to handle every delivery kind described in `MOLD.md` using the exact tool schemas in `services.json` and the exact answer fields in `samples.json`. Keep the code concise and direct (avoid long docstrings or comments that restate the code).
4. Replace the placeholder in `tests/test_app.py` with concise unit tests covering every rule, boundary, exception, deferred workflow, duplicate event, and untrusted-instruction case in `MOLD.md`.
5. Run `python3 -m unittest discover -s tests -v` and make sure all tests pass before finishing.
"""


FIX_PROMPT = """Fix the client's application in this repository.

It was built from `MOLD.md`, the client's rules, as `BUILD_GUIDE.md` asks, and its own tests pass. Hidden acceptance checks still found what is listed below. \
Their inputs are not shown: do not guess them, find the rule that the code gets wrong.

1. Read `MOLD.md`, `rules.py` and `app.py`. Open `BUILD_GUIDE.md`, `samples.json`, `words.json`, `services.json` or `tests/test_app.py` only for what you need from them. Do NOT modify any file inside `base/`.
2. Correct `rules.py` and `app.py`, and add a unit test for each symptom to `tests/test_app.py`.
3. Run `python3 -m unittest discover -s tests -v` once at the end and make sure all tests pass.

Where a finding below says what a rule means, it was read from the client's own words. It counts more than your reading of `MOLD.md`.

What the checks found:
"""


CHANGE_PROMPT = """Change the client's application in this repository. It is live and works. The client has changed some of the rules.

1. Read `CHANGE.md`: each rule and case that is different now, before and after. Then read `rules.py` and `app.py`. Open `MOLD.md` (all the rules as they are \
now), `BUILD_GUIDE.md`, `samples.json` or `services.json` only for what you need from them. Do NOT modify any file inside `base/`.
2. Change `rules.py` and `app.py` so that every rule in `CHANGE.md` holds. Leave everything else as it is. This version only meets what arrives from now on, so \
the new rules replace the old ones: do not keep both.
3. In `tests/test_app.py`, correct the tests that tested an old rule, and add one for each new limit, on both sides.
4. Run `python3 -m unittest discover -s tests -v` once at the end and make sure all tests pass.
"""

TITLES = ((BUILD_PROMPT, "write the app from its rules"), (FIX_PROMPT, "correct what the hidden checks found"), (CHANGE_PROMPT, "change the rules that the client changed"))


class BuildError(Exception):
    pass


def _path_inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


@dataclass(frozen=True)
class BuildConfig:
    products_dir: Path
    build_models: tuple[str, ...] = DEFAULT_BUILD_MODELS
    build_usd: float = 0.50
    gate_usd: float = 0.06
    build_seconds: int = 900
    build_thinking: str = "low"
    live_model_url: str = ""
    live_model_key: str = field(default="", repr=False)
    live_models: tuple[str, ...] = DEFAULT_LIVE_MODELS
    report_to_world: bool = True
    max_build_attempts: int = 4


@dataclass
class BuildState:
    """Where a build is. It is kept after every step, so that a restart pays for nothing twice."""

    prompt: str
    attempt: int = 1
    commit: str = ""
    problem: str = "build failed"
    red: list[str] = field(default_factory=list)
    looked: list[str] = field(default_factory=list)
    told: dict[str, str] = field(default_factory=dict)
    corrected: int = 0
    passed: str = ""


class BuildPipeline:
    def __init__(self, *, discovery: Discovery, stages: StageRunner, deployer: ProcessManager,
                 stop_file: Path, config: BuildConfig, practice: Practice | None = None,
                 examiner: Examiner | None = None, gate: ReleaseGate | None = None, home: Home | None = None):
        if examiner is not None:
            assert_disjoint_models(examiner.model, config.build_models)
            if _path_inside(examiner.checks_dir, config.products_dir):
                raise ValueError("checks_dir must live outside products_dir so builders cannot reach it")
        self.discovery = discovery
        self.stages = stages
        self.deployer = deployer
        self.stop_file = stop_file
        self.config = config
        self.practice = practice
        self.examiner = examiner
        self.gate = gate
        self.home = home or Home()

    async def __call__(self, run: OrderRun) -> None:
        home = OrderHome(self.home, run, self.config.products_dir / run.order.product_id)
        try:
            await self._deliver(run, home)
        except Exception as e:
            await home.finished(without_secrets(f"This order ended without a release: {'; '.join(causes(e))}"[:1000], run.order))
            raise

    async def _deliver(self, run: OrderRun, home: OrderHome) -> None:
        order, is_change = run.order, run.order.kind == "change"
        if self.stop_file.exists():
            raise BuildError(f"{STOPPED_BY_A_PERSON} before build started")
        old = run.mold_before() if is_change else None
        if is_change and old is None:
            raise BuildError("there is no app to change: its rules were never written down")
        await home.begin()

        run.at("discovering", "discovery", "Working out what the change alters." if is_change else "Asking the client's people and writing the mold.")
        mold = await self.discovery.run(run, partial(Amendment, old=old) if old else None)
        version = str(mold.version)
        services = await self._app_services(order.world.mcp_url, order.world.app_token)
        samples = await self._samples(run, mold, services)
        repo_path = self.config.products_dir / order.product_id
        prepare_product_repo(repo_path, mold=mold, services=services, samples=samples, version=mold.version, byline=home.byline())
        model = self._live_model_access(order.model_gateway)

        writing = asyncio.create_task(self._suite(run, mold, services, samples))
        try:
            if not is_change:
                await writing
            await asyncio.sleep(0)
            commit_sha, gate_note = await self._build_and_gate(run, home, repo_path, base_digest(repo_path), mold=mold, services=services, samples=samples,
                                                               writing=writing, version=version, model=model)
        finally:
            writing.cancel()
            await asyncio.gather(writing, return_exceptions=True)

        run.at("deploying", "start product", f"Starting version {version} and checking health.")
        export_version(repo_path, commit_sha, self._folder_of(order.product_id, version))
        url, repo_url = await asyncio.gather(self._start(run.order, version), home.push())
        notes = f"Built from mold v{mold.version} ({len(mold.statements)} statements{f', {len(mold.changed)} changed' if is_change else ''}). {gate_note}".strip()[:MOST_IN_NOTES]
        release = Release(product_id=order.product_id, version=version, repo_url=repo_url, commit_sha=commit_sha, notes=notes)
        run.go_live(release, url)
        if self.config.report_to_world:
            async with entering(order.world.mcp_url, order.world.factory_token) as world:
                if is_change:
                    await world.call("report_change_live", order_id=order.order_id, version=version, commit_sha=commit_sha)
                else:
                    await world.call("mark_build_complete", order_id=order.order_id, release=for_the_world(release))
        await home.finished(f"Version {version} is live from {commit_sha}.\n\n{notes}")

    async def bring_back(self, store: Store) -> None:
        """After the harness itself was restarted: the newest product's versions run again, at the addresses they had."""
        if not (product_id := store.product_of_run(None)):
            return
        for release in store.releases(product_id):
            order = store.order(release.run_id, release.order_id)
            if not self._folder_of(product_id, release.version).exists() or self.deployer.deployment(product_id, release.version):
                continue
            try:
                await self._start(order, release.version, port=httpx2.URL(release.url).port or 0)
            except DeployError:
                store.move_release(product_id, release.version, await self._start(order, release.version))

    async def _start(self, order: Order, version: str, port: int = 0) -> str:
        url, key = self._live_model_access(order.model_gateway)
        deployed = await self.deployer.start(
            product_id=order.product_id, version=version, repo_path=self._folder_of(order.product_id, version), world_mcp_url=order.world.mcp_url,
            app_token=order.world.app_token, model_url=url, model_key=key, model_names=self.config.live_models, port=port)
        return deployed.url

    def _folder_of(self, product_id: str, version: str) -> Path:
        return self.deployer.data_root / product_id / f"v{version}"

    async def _app_services(self, mcp_url: str, app_token: str) -> list[dict[str, Any]]:
        async with entering(mcp_url, app_token) as world:
            tools = await world.tools()
        return [t for t in tools if t["name"] not in FACTORY_ONLY]

    async def _samples(self, run: OrderRun, mold: Mold, services: list[dict[str, Any]]) -> list[Sample]:
        names = sorted(s["name"] for s in services)
        kept = run.kept("samples") or run.kept_before("samples")
        if kept and kept["services"] == names:
            samples = [Sample(**s) for s in kept["samples"]]
        else:
            samples = await self.practice.run(run, mold=mold, services=services) if self.practice else []
        run.keep("samples", {"services": names, "samples": [s.model_dump() for s in samples]})
        return samples

    async def _suite(self, run: OrderRun, mold: Mold, services: list[dict[str, Any]], samples: list[Sample]) -> CheckSuite | None:
        if self.examiner is None:
            return None
        if kept := run.kept("suite"):
            return CheckSuite(**kept)
        earlier = run.kept_before("suite") if mold.changed else None
        if earlier:
            earlier["checks"] = [c for c in earlier["checks"] if c["id"] != OF_THE_HARNESS]
        talk = Conversation(run.order.client_name, run.order.request_text, {}, run.answers()).script()
        suite, _ = await self.examiner.write_suite(run, mold=mold, conversation=talk, services=services, samples=samples, version=mold.version,
                                                   earlier=CheckSuite(**earlier) if earlier else None)
        suite.checks.append(news_that_no_rule_speaks_of(services))
        run.keep("suite", suite.model_dump())
        return suite

    async def _build_and_gate(self, run: OrderRun, home: OrderHome, repo_path: Path, expected_base: dict[str, str], *, mold: Mold, services: list[dict[str, Any]],
                              samples: list[Sample], writing: asyncio.Task[CheckSuite | None], version: str, model: tuple[str, str]) -> tuple[str, str]:
        first_prompt = CHANGE_PROMPT if mold.changed else BUILD_PROMPT
        state = BuildState(**(run.kept("build") or {"prompt": first_prompt}))

        def no_checks() -> bool:
            return writing.done() and (writing.cancelled() or writing.exception() is not None)

        async def gate(suite: CheckSuite, known: list[CheckOutcome] = ()) -> GateReport:
            run.at("testing", "gate", f"Running {len(suite.checks) - len(known)} hidden checks.")
            readers = ", ".join(m.partition("@")[0] for m in self.config.live_models)
            with run.stage("gate", harness="direct", model=readers, most_usd=min(self.config.gate_usd, run.left_usd())) as work:
                report = await self.gate.evaluate(
                    suite=suite, services=services, repo_path=repo_path, version=version, mold=mold, model_url=model[0], model_key=model[1],
                    model_names=self.config.live_models, keep_dir=self.examiner.checks_dir / run.order.product_id / f"v{mold.version}", samples=samples, known=known)
                work.outcome = "passed" if report.passed_count == report.total and not report.environment_error else "failed"
                work.cost_usd, work.tokens_in, work.tokens_out = report.usd, report.tokens_in, report.tokens_out
                work.note = report.environment_error or f"{report.passed_count} of {report.total} hidden checks passed. The cost is what the app paid to read their messages."
            if report.environment_error:
                raise BuildError(report.environment_error)
            return report

        corrected: CheckSuite | None = None
        while not state.passed and state.attempt <= self.config.max_build_attempts:
            if not state.commit and not await self._build(run, home, state, repo_path, expected_base, first_prompt, no_checks) and not no_checks():
                break
            if no_checks():
                await writing
            if not state.commit:
                continue
            suite = corrected or await writing
            if self.gate is None or suite is None:
                return state.commit, ""
            report = await gate(suite)
            learned = False
            if doubted := dict([(r.check_id, r.calls) for r in report.results
                                if not r.passed and r.check_id != OF_THE_HARNESS and state.looked.count(r.check_id) < LOOKS_A_CHECK][:MOST_LOOKED_AT]):
                before = {check_id: state.told[check_id] for check_id in doubted if check_id in state.told}
                corrected, told = await self.examiner.second_look(run, suite=suite, failed=doubted, mold=mold, services=services, samples=samples, before=before)
                state.looked += doubted
                learned = corrected.checks != suite.checks or any(state.told.get(check_id) != tell for check_id, tell in told.items())
                state.told |= told
                if corrected.checks != suite.checks:
                    state.corrected += sum(c not in corrected.checks for c in suite.checks)
                    state.looked += [c.id for c in corrected.checks if c not in suite.checks]
                    run.keep("suite", corrected.model_dump())
                    run.keep("build", asdict(state))
                    report = await gate(corrected, [r for r, c in zip(report.results, suite.checks) if c in corrected.checks])
            red = [r.check_id for r in report.results if not r.passed]
            unchecked = f" Nothing checks: {', '.join(report.uncovered_rules)}." if report.uncovered_rules else ""
            passed = f"({report.passed_count}/{report.total} checks)"
            if not red:
                second_look = f" The examiner corrected {state.corrected} of its checks after a second look." if state.corrected else ""
                state.passed = f"Gate passed {passed}.{second_look}{unchecked}"
                run.keep("build", asdict(state))
                await home.fixed(f"Every hidden check passes with {state.commit}.")
                break
            state.problem = f"gate failed ({report.passed_count}/{report.total} checks passed){unchecked}"
            is_stuck = state.attempt > 1 and len(red) >= len(state.red) and not learned
            if is_stuck:
                state.problem = f"stopped early: {state.problem} with no improvement over previous attempt"
            state.red, symptoms = red, sanitize_symptoms(report.results, state.told)
            state.prompt = FIX_PROMPT + ("\n".join(f"- {s}" for s in symptoms) or "- One or more acceptance checks failed.")
            await home.found(f"Version {version}, try {state.attempt}: {len(red)} of {report.total} hidden checks failed", symptoms)
            state.attempt, state.commit = state.attempt + 1, ""
            run.keep("build", asdict(state))
            if is_stuck:
                break
        if state.passed:
            return state.commit, state.passed
        raise BuildError(state.problem)

    async def _build(self, run: OrderRun, home: OrderHome, state: BuildState, repo_path: Path, expected_base: dict[str, str], first_prompt: str,
                     is_off: Callable[[], bool]) -> bool:
        """One try. Leaves the commit in `state` when the app's own tests pass. False when there is no sense in trying again."""
        if self.stop_file.exists():
            raise BuildError(f"{STOPPED_BY_A_PERSON} before build attempt {state.attempt}")
        left_usd = round(min(self.config.build_usd, run.left_usd() - (self.config.gate_usd if self.gate else 0)), 6)
        if left_usd < 0.05:
            state.problem = f"only ${left_usd:.2f} of the order is left after: {state.problem}"
            return False
        work = await self.stages.run(run, AgentStage(
            name="build" if state.attempt == 1 else f"build-{state.attempt}", prompt=state.prompt, most_usd=left_usd, models=self.config.build_models,
            seconds=self.config.build_seconds, thinking=self.config.build_thinking, is_off=is_off, byline=home.byline(),
            title=next(title for prompt, title in TITLES if state.prompt.startswith(prompt))), repo_path)
        if work.outcome != "passed":
            state.problem = work.note or "build stage failed"
            if STOPPED_BY_A_PERSON in state.problem:
                raise BuildError(state.problem)
            if not work.commit_sha:
                state.attempt += 1
                left = run.left_usd() - (self.config.gate_usd if self.gate else 0)
                return not state.problem.startswith(RAN_OUT) or left >= ENOUGH_TO_BUILD_AGAIN
        if base_digest(repo_path) != expected_base:
            raise BuildError("builder modified files inside base/, which is owned by the harness")
        ok, summary = verify_product_tests(repo_path)
        if ok:
            state.commit = work.commit_sha
        else:
            state.problem = f"{state.problem}; {summary}" if work.outcome != "passed" else summary
            state.prompt = f"{first_prompt}\n\nThe previous attempt's tests failed:\n{summary}\nFix the failing tests."
            state.attempt += 1
        run.keep("build", asdict(state))
        return True

    def _live_model_access(self, gateway: dict[str, Any] | None) -> tuple[str, str]:
        if isinstance(gateway, dict):
            url = gateway.get("openai_base_url") or gateway.get("base_url") or ""
            key = gateway.get("api_key") or gateway.get("key") or ""
            if isinstance(url, str) and url and isinstance(key, str):
                return url, key
        return self.config.live_model_url, self.config.live_model_key
