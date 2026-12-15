from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .contract import Release
from .deploy import ProcessManager
from .discovery import FACTORY_ONLY, Discovery
from .orders import OrderRun
from .products import base_digest, prepare_product_repo, verify_product_tests
from .stages import STOPPED_BY_A_PERSON, AgentStage, StageRunner
from .world import entering

DEFAULT_BUILD_MODELS = ("z-ai/glm-5.3:free", "z-ai/glm-5.3", "google/gemini-4-neon")
DEFAULT_LIVE_MODELS = ("z-ai/glm-5.3@z-ai", "google/gemini-4-neon@google-ai-studio+google-vertex/global")

BUILD_PROMPT = """Build the client's application in this repository.

1. Read `BUILD_GUIDE.md`, `MOLD.md`, `mold.json`, `services.json`, and `base/__init__.py` (plus `base/runtime.py` and `base/testing.py`).
2. Do NOT modify any file inside `base/`.
3. Implement the client's deterministic rules in `rules.py` and wire `app.py` (`async def handle(ctx: DeliveryContext) -> Reply`) to handle every delivery kind described in `MOLD.md` using the exact tool schemas in `services.json`. Keep the code concise and direct (avoid long docstrings or comments that restate the code).
4. Replace the placeholder in `tests/test_app.py` with concise unit tests covering every rule, boundary, exception, deferred workflow, duplicate event, and untrusted-instruction case in `MOLD.md`.
5. Run `python3 -m unittest discover -s tests -v` and make sure all tests pass before finishing.
"""


class BuildError(Exception):
    pass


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
    max_build_attempts: int = 2


class BuildPipeline:
    def __init__(self, *, discovery: Discovery, stages: StageRunner, deployer: ProcessManager,
                 stop_file: Path, config: BuildConfig):
        self.discovery = discovery
        self.stages = stages
        self.deployer = deployer
        self.stop_file = stop_file
        self.config = config

    async def __call__(self, run: OrderRun) -> None:
        order = run.order
        if order.kind != "new_product":
            raise BuildError("change orders are not wired yet")
        if self.stop_file.exists():
            raise BuildError(f"{STOPPED_BY_A_PERSON} before build started")

        run.at("discovering", "discovery", "Asking the client's people and writing the mold.")
        mold = await self.discovery.run(run)

        services = await self._app_services(order.world.mcp_url, order.world.app_token)
        repo_path = self.config.products_dir / order.product_id
        prepare_product_repo(repo_path, mold=mold, services=services, version=1)
        expected_base = base_digest(repo_path)

        commit_sha = await self._build_with_retries(run, repo_path, expected_base)

        run.at("deploying", "start product", "Starting version 1 and checking health.")
        model_url, model_key = self._live_model_access(order.model_gateway)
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
        release = Release(
            product_id=order.product_id,
            version="1",
            repo_url=f"file://{repo_path}",
            commit_sha=commit_sha,
            notes=f"Built from mold v{mold.version} ({len(mold.statements)} statements).",
        )
        run.go_live(release, deployment.url)
        if self.config.report_to_world:
            async with entering(order.world.mcp_url, order.world.factory_token) as world:
                await world.call("mark_build_complete", order_id=order.order_id, release=dict(release))

    async def _app_services(self, mcp_url: str, app_token: str) -> list[dict[str, Any]]:
        async with entering(mcp_url, app_token) as world:
            tools = await world.tools()
        return [t for t in tools if t["name"] not in FACTORY_ONLY]

    async def _build_with_retries(self, run: OrderRun, repo_path: Path, expected_base: dict[str, str]) -> str:
        last_problem = "build failed"
        prompt = BUILD_PROMPT
        spent_usd = 0.0
        for attempt in range(1, self.config.max_build_attempts + 1):
            if self.stop_file.exists():
                raise BuildError(f"{STOPPED_BY_A_PERSON} before build attempt {attempt}")
            left_usd = round(self.config.build_usd - spent_usd, 6)
            if left_usd < 0.05:
                raise BuildError(f"only ${left_usd:.2f} of build share left after: {last_problem}")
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
            spent_usd += work.cost_usd if work.cost_usd is not None else left_usd
            if work.outcome != "passed":
                last_problem = work.note or "build stage failed"
                if STOPPED_BY_A_PERSON in last_problem or "reached its share" in last_problem:
                    raise BuildError(last_problem)
                continue
            if base_digest(repo_path) != expected_base:
                last_problem = "builder modified files inside base/, which is owned by the harness"
                raise BuildError(last_problem)
            ok, summary = verify_product_tests(repo_path)
            if ok:
                return work.commit_sha
            last_problem = summary
            prompt = f"{BUILD_PROMPT}\n\nThe previous attempt's tests failed:\n{summary}\nFix the failing tests."
        raise BuildError(last_problem)

    def _live_model_access(self, gateway: dict[str, Any] | None) -> tuple[str, str]:
        if isinstance(gateway, dict):
            url = gateway.get("openai_base_url") or gateway.get("base_url") or ""
            key = gateway.get("api_key") or gateway.get("key") or ""
            if isinstance(url, str) and url and isinstance(key, str):
                return url, key
        return self.config.live_model_url, self.config.live_model_key
