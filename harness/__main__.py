"""Start the harness.

    python -m harness look             record the world's tools when an order arrives, then wait
    python -m harness contract-check   the same, then release a stand-in that takes no action
    python -m harness build            discover rules, build a product from base + mold, and serve it live

Sim Hours reaches it over the relay when SIMHOURS_RELAY_KEY is set, and over https when SIMHOURS_REGISTRATION_SECRET is.
Settings come from the environment, or from `.env` beside this repository.
"""

import argparse
import asyncio
import logging
import os
import shutil
import sys
from pathlib import Path

import uvicorn

from .carry import starting_from
from .contact import contract_check, look, stand_in
from .deploy import ProcessManager
from .discovery import LIVE_ASKERS, WRITERS, Discovery
from .door import FrontDoor, Identity
from .gate import ReleaseGate
from .home import home_from_env
from .judge import JUDGE_USD, Examiner
from .memory import ModelMemory
from .models import OPUS_MODEL, Upstream, catalog_from, resolve_pool
from .pipeline import DEFAULT_BUILD_MODELS, DEFAULT_LIVE_MODELS, BuildConfig, BuildPipeline
from .practice import EVERY_MODEL, Practice
from .relay import Relay
from .serve import serving
from .stages import PYTHON_IMAGE, StageRunner, cleanup_leftover_boxes
from .store import Caps, Store

ROOT = Path(__file__).resolve().parent.parent
OPENROUTER_URL = "https://openrouter.ai/api/v1"
ANTHROPIC_URL = "https://api.anthropic.com"
RELAY_URL = "https://simhours.10academy.org/api/mcp/relay"


def read_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        name, separator, value = line.strip().partition("=")
        if separator and not name.startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("'\""))


def raised_orders() -> dict[str, float]:
    """`ORDER_BUDGET_RAISED=order-1=1.50` raises the limit of that order only."""
    pairs = [pair.split("=") for pair in os.environ.get("ORDER_BUDGET_RAISED", "").split(",") if pair.strip()]
    return {order_id.strip(): float(usd) for order_id, usd in pairs}


def dollars(name: str, default: float | None) -> float | None:
    text = os.environ.get(name, "").strip()
    if not text:
        return default
    value = float(text)
    if not 0 < value < float("inf"):
        sys.exit(f"{name} must be more than zero, not {text}")
    return value


def in_sandbox() -> bool:
    return bool(os.environ.get("SIMHOURS_WORKDIR"))


async def serve(mode: str) -> None:
    secret = os.environ.get("SIMHOURS_REGISTRATION_SECRET", "")
    relay_key = os.environ.get("SIMHOURS_RELAY_KEY", "")
    if not secret and not relay_key and not in_sandbox():
        sys.exit("Set SIMHOURS_RELAY_KEY (a relay endpoint) or SIMHOURS_REGISTRATION_SECRET (an https one). Sim Hours shows it once, "
                 "when you register the harness.")
    port = int(os.environ.get("PORT") or 8080)
    work = Path(os.environ["SIMHOURS_WORKDIR"]) if in_sandbox() else ROOT / "var"
    traces = work / "traces" if in_sandbox() else ROOT / "traces" / "live"
    conversations = work / "conversations" if in_sandbox() else ROOT / "conversations"
    caps = Caps(order_usd=dollars("ORDER_BUDGET_USD", 1.0), run_usd=dollars("SIMHOURS_BUDGET_USD", None), raised=raised_orders())
    store = Store(work / "harness.db", traces)
    deployer = ProcessManager(work / "products")
    await cleanup_leftover_boxes()
    pipeline = None
    try:
        async with serving(stand_in) as stand_in_url:
            if mode == "look":
                pipeline = look(work / "contact")
                identity = Identity()
            elif mode == "contract-check":
                pipeline = contract_check(work / "contact", stand_in_url)
                identity = Identity()
            else:
                upstream_url = os.environ.get("SIMHOURS_MODEL_OPENAI_BASE_URL") or OPENROUTER_URL
                upstream_key = os.environ.get("SIMHOURS_MODEL_API_KEY") or os.environ.get("OPEN_ROUTER_API_KEY", "")
                if not upstream_key:
                    sys.exit("OPEN_ROUTER_API_KEY (or SIMHOURS_MODEL_API_KEY) is required for build mode.")
                upstream = Upstream(upstream_url, upstream_key)
                anthropic_url = os.environ.get("SIMHOURS_MODEL_ANTHROPIC_BASE_URL") or ANTHROPIC_URL
                anthropic_key = os.environ.get("SIMHOURS_MODEL_API_KEY") or os.environ.get("ANTHROPIC_API_KEY", "")
                fetch_catalog = bool(
                    os.environ.get("SIMHOURS_MODEL_OPENAI_BASE_URL")
                    or os.environ.get("HARNESS_READER_MODEL")
                    or os.environ.get("HARNESS_BUILDER_MODEL")
                    or os.environ.get("HARNESS_JUDGE_MODEL")
                    or not anthropic_key
                )
                catalog = await catalog_from(upstream) if fetch_catalog else {}
                pool = resolve_pool(
                    catalog=catalog,
                    default_askers=LIVE_ASKERS,
                    default_writers=WRITERS,
                    default_build=DEFAULT_BUILD_MODELS,
                    default_live=DEFAULT_LIVE_MODELS,
                    env=dict(os.environ),
                    has_anthropic=bool(anthropic_key),
                )
                logging.getLogger("harness").info(
                    "resolved model pool: build=%s live=%s judge=%s (%s)",
                    ", ".join(pool.build_models), ", ".join(pool.live_models), pool.judge_model or "none", pool.judge_backend,
                )
                stop_file = work / "STOP"
                discovery = Discovery(upstream=upstream, prices=ROOT / "router" / "prices.json",
                                      keep=conversations, stop_file=stop_file, askers=pool.askers, writers=pool.writers,
                                      most_usd=0.75)
                practice = Practice(upstream=upstream, prices=ROOT / "router" / "prices.json", keep=conversations, stop_file=stop_file,
                                    models=pool.practice)
                memory = ModelMemory(work / "models.jsonl", [f"openrouter/{m}" for m in pool.build_models])
                stages = StageRunner(router=ROOT / "router", upstream=upstream, memory=memory,
                                     keep=work / "stages", stop_file=stop_file, image=PYTHON_IMAGE if shutil.which("docker") else "",
                                     prices=pool.prices, judge_model=pool.judge_model)
                examiner = (
                    Examiner(
                        upstream=Upstream(anthropic_url, anthropic_key) if pool.judge_backend == "anthropic" else upstream,
                        checks_dir=work / "checks",
                        stop_file=stop_file,
                        model=pool.judge_model,
                        builder_models=pool.build_models,
                        effort=os.environ.get("JUDGE_EFFORT") or "low",
                        most_usd=1.0 if os.environ.get("JUDGE_EFFORT") == "high" else JUDGE_USD,
                        usd_per_million=pool.judge_usd,
                        backend="anthropic" if pool.judge_backend == "anthropic" else "openai",
                        prices=ROOT / "router" / "prices.json",
                        fallback_upstream=upstream if pool.judge_backend == "anthropic" else None,
                    )
                    if pool.judge_model else None
                )
                gate = ReleaseGate(money_repeats=2) if examiner is not None else None
                pipeline = BuildPipeline(
                    discovery=discovery, stages=stages, deployer=deployer, stop_file=stop_file,
                    practice=practice, examiner=examiner, gate=gate, home=home_from_env(dict(os.environ)),
                    config=BuildConfig(
                        products_dir=work / "repos",
                        build_models=pool.build_models,
                        live_model_url=upstream_url,
                        live_model_key=upstream_key,
                        live_models=pool.live_models,
                        repair_reserve_usd=0.30,
                        micro_mutate_count=3,
                    ),
                )
                models_listed = [*pool.build_models, *([examiner._model_label()] if examiner else [])]
                identity = Identity(harnesses=["pi-1.8.0"], models=models_listed)
            if earlier := os.environ.get("HARNESS_START_FROM"):
                taking_orders = starting_from(Path(earlier), pipeline, products_dir=work / "repos")
            else:
                taking_orders = pipeline
            if not secret and not relay_key:
                logging.getLogger("harness").warning("the sandbox gave no secret, so the front door takes unsigned calls")
            door = FrontDoor(secret=secret or relay_key or None, store=store, pipeline=taking_orders, identity=identity, caps=caps)
            relay = Relay(door, os.environ.get("SIMHOURS_RELAY_URL") or RELAY_URL, relay_key, keep=work / "relay-shapes.jsonl")
            server = uvicorn.Server(uvicorn.Config(door.app, host=os.environ.get("HOST") or "127.0.0.1", port=port,
                                                   log_level="info"))
            if isinstance(pipeline, BuildPipeline):
                await pipeline.bring_back(store)
            async with door.working():
                ways_in = [asyncio.create_task(way) for way in ([relay.run()] if relay_key else []) + ([server.serve()] if secret or in_sandbox() else [])]
                try:
                    await asyncio.wait(ways_in, return_when=asyncio.FIRST_COMPLETED)
                finally:
                    for way in ways_in:
                        way.cancel()
                    await asyncio.gather(*ways_in, return_exceptions=True)
    finally:
        if isinstance(pipeline, BuildPipeline):
            await pipeline.close()
        await deployer.close()
        store.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python -m harness", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["look", "contract-check", "build"])
    chosen = parser.parse_args().mode
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    read_env_file(ROOT / ".env")
    asyncio.run(serve(chosen))
