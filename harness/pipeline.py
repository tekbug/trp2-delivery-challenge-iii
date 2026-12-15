from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .contract import Release, for_the_world
from .deploy import ProcessManager
from .discovery import FACTORY_ONLY, Discovery
from .gate import GateReport, ReleaseGate
from .judge import Examiner, assert_disjoint_models
from .mold import Conversation
from .orders import OrderRun
from .practice import Practice, Sample
from .products import base_digest, prepare_product_repo, verify_product_tests
from .stages import RAN_OUT, STOPPED_BY_A_PERSON, AgentStage, StageRunner
from .world import entering

DEFAULT_BUILD_MODELS = ("z-ai/glm-5.3:free", "z-ai/glm-5.3", "google/gemini-4-neon")
DEFAULT_LIVE_MODELS = ("z-ai/glm-5.3@z-ai", "google/gemini-4-neon@google-ai-studio+google-vertex/global")

BUILD_PROMPT = """Build the client's application in this repository.

1. Read `BUILD_GUIDE.md`, `MOLD.md`, `mold.json`, `services.json`, `samples.json`, and `base/__init__.py` (plus `base/runtime.py` and `base/testing.py`).
2. Do NOT modify any file inside `base/`.
3. Implement the client's deterministic rules in `rules.py` and wire `app.py` (`async def handle(ctx: DeliveryContext) -> Reply`) to handle every delivery kind described in `MOLD.md` using the exact tool schemas in `services.json` and the exact answer fields in `samples.json`. Keep the code concise and direct (avoid long docstrings or comments that restate the code).
4. Replace the placeholder in `tests/test_app.py` with concise unit tests covering every rule, boundary, exception, deferred workflow, duplicate event, and untrusted-instruction case in `MOLD.md`.
5. Run `python3 -m unittest discover -s tests -v` and make sure all tests pass before finishing.
"""


FIX_PROMPT = """Fix the client's application in this repository.

It was built from `MOLD.md`, the client's rules, as `BUILD_GUIDE.md` asks, and its own tests pass. Hidden acceptance checks still found what is listed below. \
Their inputs are not shown: do not guess them, find the rule that the code gets wrong.

1. Read `MOLD.md`, `rules.py` and `app.py`. Open `BUILD_GUIDE.md`, `samples.json`, `services.json` or `tests/test_app.py` only for what you need from them. Do NOT modify any file inside `base/`.
2. Correct `rules.py` and `app.py`, and add a unit test for each symptom to `tests/test_app.py`.
3. Run `python3 -m unittest discover -s tests -v` once at the end and make sure all tests pass.

What the checks found:
"""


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
    build_seconds: int = 900
    build_thinking: str = "low"
    live_model_url: str = ""
    live_model_key: str = field(default="", repr=False)
    live_models: tuple[str, ...] = DEFAULT_LIVE_MODELS
    report_to_world: bool = True
    max_build_attempts: int = 3


class BuildPipeline:
    def __init__(self, *, discovery: Discovery, stages: StageRunner, deployer: ProcessManager,
                 stop_file: Path, config: BuildConfig, practice: Practice | None = None,
                 examiner: Examiner | None = None, gate: ReleaseGate | None = None):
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

    async def __call__(self, run: OrderRun) -> None:
        order = run.order
        if order.kind != "new_product":
            raise BuildError("change orders are not wired yet")
        if self.stop_file.exists():
            raise BuildError(f"{STOPPED_BY_A_PERSON} before build started")

        run.at("discovering", "discovery", "Asking the client's people and writing the mold.")
        mold = await self.discovery.run(run)

        services = await self._app_services(order.world.mcp_url, order.world.app_token)
        samples: list[Sample] = await self.practice.run(run, mold=mold, services=services) if self.practice else []
        repo_path = self.config.products_dir / order.product_id
        prepare_product_repo(repo_path, mold=mold, services=services, samples=samples, version=1)
        expected_base = base_digest(repo_path)

        suite, checks_path = None, None
        if self.examiner is not None:
            conversation = Conversation(order.client_name, order.request_text, {}, run.answers()).script()
            suite, checks_path = await self.examiner.write_suite(
                run, mold=mold, conversation=conversation, services=services, samples=samples, version=1,
            )

        model_url, model_key = self._live_model_access(order.model_gateway)
        commit_sha, gate_note = await self._build_and_gate(
            run, repo_path, expected_base, mold=mold, services=services, samples=samples, suite=suite, checks_path=checks_path,
            model_url=model_url, model_key=model_key,
        )

        run.at("deploying", "start product", "Starting version 1 and checking health.")
        deployment = await self.deployer.start(
            product_id=order.product_id,
            version="1",
            repo_path=repo_path,
            world_mcp_url=order.world.mcp_url,
            app_token=order.world.app_token,
            model_url=model_url,
            model_key=model_key,
            model_names=self.config.live_models,
        )
        notes = f"Built from mold v{mold.version} ({len(mold.statements)} statements)."
        if gate_note:
            notes = f"{notes} {gate_note}"
        release = Release(
            product_id=order.product_id,
            version="1",
            repo_url=f"file://{repo_path}",
            commit_sha=commit_sha,
            notes=notes,
        )
        run.go_live(release, deployment.url)
        if self.config.report_to_world:
            async with entering(order.world.mcp_url, order.world.factory_token) as world:
                await world.call("mark_build_complete", order_id=order.order_id, release=for_the_world(release))

    async def _app_services(self, mcp_url: str, app_token: str) -> list[dict[str, Any]]:
        async with entering(mcp_url, app_token) as world:
            tools = await world.tools()
        return [t for t in tools if t["name"] not in FACTORY_ONLY]

    async def _build_and_gate(
        self,
        run: OrderRun,
        repo_path: Path,
        expected_base: dict[str, str],
        *,
        mold: Any,
        services: list[dict[str, Any]],
        samples: list[Sample],
        suite: Any,
        checks_path: Path | None,
        model_url: str,
        model_key: str,
    ) -> tuple[str, str]:
        last_problem = "build failed"
        prompt = BUILD_PROMPT
        best_passed = -1
        for attempt in range(1, self.config.max_build_attempts + 1):
            if self.stop_file.exists():
                raise BuildError(f"{STOPPED_BY_A_PERSON} before build attempt {attempt}")
            left_usd = round(min(self.config.build_usd, run.left_usd()), 6)
            if left_usd < 0.05:
                raise BuildError(f"only ${left_usd:.2f} of the order is left after: {last_problem}")
            stage_name = "build" if attempt == 1 else f"build-{attempt}"
            stage = AgentStage(
                name=stage_name,
                prompt=prompt,
                most_usd=left_usd,
                models=self.config.build_models,
                seconds=self.config.build_seconds,
                thinking=self.config.build_thinking,
            )
            work = await self.stages.run(run, stage, repo_path)
            if work.outcome != "passed":
                last_problem = work.note or "build stage failed"
                if STOPPED_BY_A_PERSON in last_problem:
                    raise BuildError(last_problem)
                if not last_problem.startswith(RAN_OUT):
                    continue
                if not work.commit_sha:
                    raise BuildError(last_problem)
            if base_digest(repo_path) != expected_base:
                raise BuildError("builder modified files inside base/, which is owned by the harness")
            ok, summary = verify_product_tests(repo_path)
            if not ok:
                last_problem = f"{last_problem}; {summary}" if work.outcome != "passed" else summary
                prompt = f"{BUILD_PROMPT}\n\nThe previous attempt's tests failed:\n{summary}\nFix the failing tests."
                continue
            if self.gate is None or suite is None:
                return work.commit_sha, ""
            run.at("testing", "gate", f"Running {len(suite.checks)} hidden checks.")
            report: GateReport = await self.gate.evaluate(
                suite=suite,
                services=services,
                repo_path=repo_path,
                version="1",
                mold=mold,
                model_url=model_url,
                model_key=model_key,
                model_names=self.config.live_models,
                keep_dir=checks_path,
                samples=samples,
            )
            if report.environment_error:
                raise BuildError(report.environment_error)
            if report.passed:
                return work.commit_sha, f"Gate passed ({report.passed_count}/{report.total} checks)."
            last_problem = f"gate failed ({report.passed_count}/{report.total} checks passed)"
            if report.uncovered_rules:
                last_problem += f"; uncovered rules: {', '.join(report.uncovered_rules)}"
            if attempt > 1 and report.passed_count <= best_passed:
                raise BuildError(f"stopped early: {last_problem} with no improvement over previous attempt")
            best_passed = max(best_passed, report.passed_count)
            symptom_lines = "\n".join(f"- {s}" for s in report.symptoms) or "- One or more acceptance checks failed."
            prompt = FIX_PROMPT + symptom_lines
        raise BuildError(last_problem)

    def _live_model_access(self, gateway: dict[str, Any] | None) -> tuple[str, str]:
        if isinstance(gateway, dict):
            url = gateway.get("openai_base_url") or gateway.get("base_url") or ""
            key = gateway.get("api_key") or gateway.get("key") or ""
            if isinstance(url, str) and url and isinstance(key, str):
                return url, key
        return self.config.live_model_url, self.config.live_model_key
