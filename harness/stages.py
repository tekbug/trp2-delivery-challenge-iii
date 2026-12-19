import asyncio
import contextlib
import json
import logging
import os
import shutil
import signal
import socket
import subprocess
import tempfile
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

from .home import Byline
from .memory import NAME as MEMORY_FILE
from .memory import ModelMemory
from .models import DEFAULT_USD_PER_MILLION, Upstream
from .orders import OrderRun, without_secrets
from .store import StageWork

IMAGE = "copperline/pi-dev:1.8.0"
PYTHON_IMAGE = "vdh/pi-builder:1.8.0"
BOX = Path(__file__).resolve().with_name("box")
STOPPED_BY_A_PERSON = "stopped by a person"
CALLED_OFF = "called off: its work can no longer be used"
LEEWAY_S = 30
BOX_PREFIX = "vdh-"
BUILDER = "builder"

log = logging.getLogger("harness.stages")


async def cleanup_leftover_boxes(prefix: str = BOX_PREFIX) -> list[str]:
    removed: list[str] = []
    try:
        containers = (await _docker("ps", "-aq", "--filter", f"name=^/{prefix}", check=False)).split()
        if containers:
            await _docker("rm", "-f", *containers, check=False)
            removed.extend(containers)
        networks = (await _docker("network", "ls", "-q", "--filter", f"name=^{prefix}", check=False)).split()
        if networks:
            await _docker("network", "rm", *networks, check=False)
            removed.extend(networks)
    except FileNotFoundError:
        return []
    return removed


RAN_OUT = "reached its share"


@dataclass(frozen=True)
class AgentStage:
    name: str
    prompt: str
    most_usd: float
    models: tuple[str, ...]
    seconds: int = 900
    thinking: str = "low"
    provider: str = "router"
    model: str = "auto"
    is_off: Callable[[], bool] = lambda: False
    title: str = ""
    byline: Byline = Byline()


@dataclass(frozen=True)
class Evidence:
    calls: list[dict]
    said: list[dict]
    records: list[dict]
    changed: bool

    @property
    def usd(self) -> float:
        return round(sum(c.get("usd") or 0 for c in self.calls), 6)


def judge(ended: str, evidence: Evidence, most_usd: float) -> tuple[str, str]:
    if ended != "finished":
        return "failed", ended
    if any(c.get("status") == 402 for c in evidence.calls) or any(r.get("kind") == "stopped" for r in evidence.records):
        return "failed", f"{RAN_OUT} of ${most_usd:.2f} after spending ${evidence.usd:.4f}"
    last = evidence.said[-1] if evidence.said else None
    if last is None:
        return "failed", "the agent said nothing"
    if last.get("stopReason") != "stop":
        return "failed", f"the agent's last message ended with {last.get('stopReason')}: {(last.get('errorMessage') or '')[:200]}"
    if not evidence.changed:
        return "failed", "the agent changed nothing"
    return "passed", ""


class StageRunner:
    """Runs an agent in a box of Docker containers, or with no image as a system user of its own, as in a sandbox that is a container itself."""

    def __init__(self, *, router: Path, upstream: Upstream, memory: ModelMemory, keep: Path, stop_file: Path,
                 image: str = IMAGE, poll_s: float = 0.5, quiet_s: float = 60,
                 prices: dict[str, dict[str, float]] | None = None, judge_model: str = ""):
        self.router = router
        self.upstream = upstream
        self.memory = memory
        self.keep = keep
        self.stop_file = stop_file
        self.image = image
        self.poll_s = poll_s
        self.quiet_s = quiet_s
        self.prices = dict(prices or {})
        self.judge_model = judge_model

    async def run(self, run: OrderRun, stage: AgentStage, product: Path) -> StageWork:
        with run.stage(stage.name, harness="pi-1.8.0", model=f"{stage.provider}/{stage.model}", most_usd=stage.most_usd) as work:
            if self.stop_file.exists():
                work.outcome, work.note, work.cost_usd = "failed", f"{STOPPED_BY_A_PERSON} before it began", 0.0
                return work
            run.at("building", stage.name, f"Started, with ${stage.most_usd:.2f} set aside.")
            started = time.monotonic()
            base = _git(product, "rev-parse", "HEAD")
            with tempfile.TemporaryDirectory() as tmp:
                out, log = Path(tmp).resolve() / "out", Path(tmp).resolve() / "log"
                out.mkdir()
                log.mkdir()
                stage_router = prepare_stage_router(self.router, stage, Path(tmp).resolve() / "router",
                                                    extra_prices=self.prices, judge_model=self.judge_model)
                (out / "prompt.txt").write_text(stage.prompt)
                lent_at_s = time.time()
                self.memory.lend(out)
                box = f"vdh-{uuid.uuid4().hex[:10]}"
                spent = partial(run.spent, work)
                ended = await (self._box(box, stage, product, out, log, spent, stage_router) if self.image
                               else self._beside_us(stage, product, out, log, spent, stage_router))
                learned = self.memory.take_back(out / MEMORY_FILE, lent_at_s)
                evidence = _evidence(out, log, product)
                work.outcome, work.note = judge(ended, evidence, stage.most_usd)
                work.cost_usd = evidence.usd
                work.tokens_in = sum(c.get("prompt") or 0 for c in evidence.calls)
                work.tokens_out = sum(c.get("output") or 0 for c in evidence.calls)
                _git(product, "add", "-A")
                diff = _git(product, "diff", "--cached")
                if work.outcome == "passed" or (diff and work.note.startswith(RAN_OUT)):
                    work.commit_sha = stage.byline.commit(product, f"{stage.name}: {stage.title or stage.prompt.strip().splitlines()[0][:72]}", work.stage_id)
                else:
                    _git(product, "reset", "-q", "--hard", base)
                    _git(product, "clean", "-qfd")
                summary = {"stage": stage.name, "box": box, "outcome": work.outcome, "note": work.note, "ended": ended, "usd": work.cost_usd,
                           "most_usd": stage.most_usd, "seconds": round(time.monotonic() - started), "calls": len(evidence.calls),
                           "refused_calls": sum(c.get("status") != 200 for c in evidence.calls), "memory_lines_kept": learned,
                           "commit": work.commit_sha, "pi_exit": (out / "exit").read_text().strip() if (out / "exit").exists() else None}
                self._save(run, stage, out, evidence, diff, summary)
        return work

    async def _box(self, name: str, stage: AgentStage, product: Path, out: Path, log: Path, spent: Callable[[float], None],
                   router_dir: Path | None = None) -> str:
        router_dir = router_dir or self.router
        gateway, builder = f"{name}-gateway", f"{name}-builder"
        try:
            await _docker("network", "create", "--internal", name)
            await _docker("run", "-d", "--name", gateway, "--network", "bridge", "-e", "UPSTREAM_KEY", "-e", f"UPSTREAM_URL={self.upstream.url}",
                          "-e", "PRICES=/router/prices.json", "-e", f"LIFETIME_S={stage.seconds + LEEWAY_S}", "-e", f"QUIET_S={self.quiet_s}", "-v", f"{BOX}:/box:ro", "-v", f"{router_dir}:/router:ro", "-v", f"{log}:/log",
                          "--entrypoint", "node", self.image, "/box/gateway.mjs", "/log/gateway.jsonl", str(stage.most_usd), *stage.models,
                          env={**os.environ, "UPSTREAM_KEY": self.upstream.key})
            await _docker("network", "connect", "--alias", "gateway", name, gateway)
            await self._until_ready(gateway)
            await _docker("run", "-d", "--name", builder, "--network", name, "-e", "GATEWAY=http://gateway:8080/v1",
                          "-e", f"ROUTER_CEILING_USD={stage.most_usd}", "-e", f"PI_PROVIDER={stage.provider}", "-e", f"PI_MODEL={stage.model}",
                          "-e", f"PI_THINKING={stage.thinking}", "-e", f"STAGE_SECONDS={stage.seconds + LEEWAY_S}", "-v", f"{BOX}:/box:ro", "-v", f"{router_dir}:/router:ro",
                          "-v", f"{product}:/work", "-v", f"{out}:/out", "--entrypoint", "sh", self.image, "/box/build.sh")
            return await self._watch(_docker("wait", builder), lambda: _docker("kill", builder, check=False), stage, log / "gateway.jsonl", spent)
        finally:
            await _docker("rm", "-f", builder, gateway, check=False)
            await _docker("network", "rm", name, check=False)

    async def _beside_us(self, stage: AgentStage, product: Path, out: Path, calls: Path, spent: Callable[[float], None],
                         router_dir: Path | None = None) -> str:
        """The builder works on a copy. It cannot read our files or our environment, and only the gateway holds the key."""
        router_dir = router_dir or self.router
        who = _another_user()
        with tempfile.TemporaryDirectory(prefix=BOX_PREFIX) as tmp, socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port, here = s.getsockname()[1], Path(tmp).resolve()
            s.close()
            shutil.copytree(product, here / "work", symlinks=True)
            shutil.copytree(router_dir, here / "router", symlinks=False)
            shutil.copy(BOX / "build.sh", here / "build.sh")
            (here / "agent").mkdir()
            if who:
                # The folders above are ours alone, and a builder that cannot pass through them cannot reach its own.
                for folder in (here, out.parent):
                    folder.chmod(0o711)
                calls.chmod(0o700)
                for folder in (here, out):
                    for path in (folder, *folder.rglob("*")):
                        os.chown(path, who["user"], who["group"], follow_symlinks=False)
            known = {"PATH": os.environ["PATH"], "LANG": "C.UTF-8"}
            gateway = await asyncio.create_subprocess_exec(
                "node", str(BOX / "gateway.mjs"), str(calls / "gateway.jsonl"), str(stage.most_usd), *stage.models, stdout=asyncio.subprocess.PIPE,
                env=known | {"UPSTREAM_KEY": self.upstream.key, "UPSTREAM_URL": self.upstream.url, "PRICES": str(router_dir / "prices.json"),
                             "LIFETIME_S": str(stage.seconds + LEEWAY_S), "QUIET_S": str(self.quiet_s), "GATEWAY_HOST": "127.0.0.1", "GATEWAY_PORT": str(port)})
            builder = None
            try:
                async with asyncio.timeout(10):
                    if b"ready" not in await gateway.stdout.readline():
                        raise RuntimeError("the model gateway did not start")
                builder = await asyncio.create_subprocess_exec(
                    "sh", str(here / "build.sh"), cwd=here / "work", start_new_session=True, **who,
                    env=known | {"HOME": str(here / "agent"), "WORK": str(here / "work"), "OUT": str(out), "ROUTER": str(here / "router"), "PI_AGENT": str(here / "agent"),
                                 "GATEWAY": f"http://127.0.0.1:{port}/v1", "ROUTER_CEILING_USD": str(stage.most_usd), "PI_PROVIDER": stage.provider, "PI_MODEL": stage.model,
                                 "PI_THINKING": stage.thinking, "STAGE_SECONDS": str(stage.seconds + LEEWAY_S)})

                async def kill() -> None:
                    _kill_all(builder)

                return await self._watch(builder.wait(), kill, stage, calls / "gateway.jsonl", spent)
            finally:
                if builder:
                    _kill_all(builder)
                    await builder.wait()
                    _take_back(here / "work", product)
                if gateway.returncode is None:
                    gateway.kill()
                await gateway.wait()

    async def _until_ready(self, gateway: str) -> None:
        for _ in range(100):
            if "ready" in await _docker("logs", gateway):
                return
            await asyncio.sleep(0.1)
        raise RuntimeError("the model gateway did not start")

    async def _watch(self, ends: Awaitable[Any], kill: Callable[[], Awaitable[Any]], stage: AgentStage, calls: Path, spent: Callable[[float], None]) -> str:
        waiting = asyncio.ensure_future(ends)
        give_up_at = time.monotonic() + stage.seconds
        try:
            while True:
                done, _ = await asyncio.wait({waiting}, timeout=self.poll_s)
                if usd := [c.get("usd") or 0 for c in _lines(calls)]:
                    spent(sum(usd) + max(usd))
                if done:
                    return "finished"
                if self.stop_file.exists():
                    await kill()
                    return STOPPED_BY_A_PERSON
                if stage.is_off():
                    await kill()
                    return CALLED_OFF
                if time.monotonic() > give_up_at:
                    await kill()
                    return f"ran past its {stage.seconds} seconds"
        finally:
            waiting.cancel()

    def _save(self, run: OrderRun, stage: AgentStage, out: Path, evidence: Evidence, diff: str, summary: dict) -> None:
        folder = self.keep / run.order.product_id / f"{time.strftime('%Y%m%d-%H%M%S')}-{run.order.order_id}-{stage.name}"
        folder.mkdir(parents=True, exist_ok=True)
        stderr = (out / "pi.err").read_text(errors="replace")[-2000:] if (out / "pi.err").exists() else ""
        files = {"result.json": json.dumps(summary, indent=2) + "\n", "gateway.jsonl": _jsonl(evidence.calls),
                 "router.jsonl": _jsonl(evidence.records), "said.jsonl": _jsonl(evidence.said), "product.diff": diff, "pi.err": stderr}
        for file, text in files.items():
            (folder / file).write_text(without_secrets(text.replace(self.upstream.key, "[hidden]") if self.upstream.key else text, run.order))


def prepare_stage_router(base_router: Path, stage: AgentStage, dest: Path, *,
                         extra_prices: dict[str, dict[str, float]] | None = None, judge_model: str = "") -> Path:
    """Return `base_router` when static router configs already cover `stage.models`, or build a stage-local router dir
    with dynamic `prices.json`, `models.json`, and `policy.yaml` so Pi + Router work seamlessly with ANY model IDs."""
    prices_path = base_router / "prices.json"
    static_prices = json.loads(prices_path.read_text(encoding="utf-8")) if prices_path.exists() else {"models": {}}
    known_models = static_prices.get("models") or {}
    all_known = all(f"openrouter/{m}" in known_models or m in known_models for m in stage.models)
    if all_known and not extra_prices and not judge_model and stage.provider == "router" and len(stage.models) >= 2:
        return base_router

    shutil.copytree(base_router, dest)
    merged_models = dict(known_models)
    for mid, usd in (extra_prices or {}).items():
        merged_models.setdefault(f"openrouter/{mid}", {"usd": usd, "cache": {"kind": "implicit", "ttl_s": None}, "source": "live catalog"})
    for mid in stage.models:
        if f"openrouter/{mid}" not in merged_models and mid not in merged_models:
            usd = (extra_prices or {}).get(mid, DEFAULT_USD_PER_MILLION)
            merged_models[f"openrouter/{mid}"] = {"usd": usd, "cache": {"kind": "implicit", "ttl_s": None}, "source": "fallback default"}
    (dest / "prices.json").write_text(json.dumps({**static_prices, "models": merged_models}, indent=2) + "\n", encoding="utf-8")

    # Register every stage model in models.json so Pi can invoke arbitrary cheap/sandbox model IDs directly or via router
    models_path = dest / "models.json"
    models_cfg = json.loads(models_path.read_text(encoding="utf-8")) if models_path.exists() else {"providers": {"openrouter": {"models": []}}}
    or_prov = models_cfg.setdefault("providers", {}).setdefault("openrouter", {})
    existing_list = {m["id"]: m for m in (or_prov.get("models") or []) if isinstance(m, dict) and "id" in m}
    overrides = or_prov.get("modelOverrides") or {}
    for mid in stage.models:
        if mid not in existing_list and mid not in overrides:
            usd = (merged_models.get(f"openrouter/{mid}") or merged_models.get(mid) or {}).get("usd") or DEFAULT_USD_PER_MILLION
            existing_list[mid] = {
                "id": mid,
                "name": mid,
                "api": "openai-completions",
                "baseUrl": "https://openrouter.ai/api/v1",
                "reasoning": False,
                "input": ["text"],
                "contextWindow": 128000,
                "maxTokens": 32768,
                "cost": {
                    "input": usd.get("input", 1.0),
                    "output": usd.get("output", 4.0),
                    "cacheRead": usd.get("cacheRead", 0.25),
                    "cacheWrite": usd.get("cacheWrite", usd.get("input", 1.0)),
                },
            }
    or_prov["models"] = list(existing_list.values())
    models_path.write_text(json.dumps(models_cfg, indent=2) + "\n", encoding="utf-8")

    # Dynamically align policy.yaml tiers + judge guard to the resolved stage models
    policy_path = dest / "policy.yaml"
    if policy_path.exists() and stage.models:
        import re as _re
        text = policy_path.read_text(encoding="utf-8")
        writer_id = f"openrouter/{stage.models[-1]}"
        if judge_model:
            j_id = judge_model if "/" in judge_model else f"anthropic/{judge_model}"
            text = _re.sub(r"^judge:\s*.*$", f"judge: {j_id}", text, flags=_re.MULTILINE)
        model_lines = ["models:"]
        for i, mid in enumerate(stage.models):
            tier = 0 if len(stage.models) > 1 and i < len(stage.models) - 1 else 1
            model_lines.append(f"  - id: openrouter/{mid}")
            model_lines.append(f"    tier: {tier}")
            model_lines.append(f"    note: Resolved dynamically for this stage.")
        text = _re.sub(r"^models:\n(?:[ \t]+.*\n)+", "\n".join(model_lines) + "\n", text, flags=_re.MULTILINE)
        text = _re.sub(r"^when_routing_is_off:\s*.*$", f"when_routing_is_off: {writer_id}", text, flags=_re.MULTILINE)
        policy_path.write_text(text, encoding="utf-8")
    return dest


def _another_user() -> dict[str, Any]:
    """Who the builder runs as. Only root can start a program as somebody else."""
    if os.geteuid() != 0:
        log.warning("not root, so the builder runs as our own user and could read what we can read")
        return {}
    import pwd

    entry = pwd.getpwnam(BUILDER)
    return {"user": entry.pw_uid, "group": entry.pw_gid, "extra_groups": []}


def _kill_all(process: asyncio.subprocess.Process) -> None:
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGKILL)


def _take_back(work: Path, product: Path) -> None:
    """What the builder left, without its history and without links, which could point at a file that only we can read."""
    for old in product.iterdir():
        if old.name != ".git":
            shutil.rmtree(old) if old.is_dir() and not old.is_symlink() else old.unlink()
    for folder, names, files in os.walk(work):
        here = product / Path(folder).relative_to(work)
        names[:] = [n for n in names if n != ".git" and not (Path(folder) / n).is_symlink()]
        here.mkdir(exist_ok=True)
        for name in files:
            if not (Path(folder) / name).is_symlink():
                shutil.copyfile(Path(folder) / name, here / name)


def _evidence(out: Path, log: Path, product: Path) -> Evidence:
    said = [m["message"] for m in _lines(out / "pi.jsonl") if m.get("type") == "message_end" and m["message"].get("role") == "assistant"]
    records = [r for f in sorted((out / "router").glob("*.jsonl")) for r in _lines(f)]
    return Evidence(_lines(log / "gateway.jsonl"), said, records, bool(_git(product, "status", "--porcelain")))


def _lines(path: Path) -> list[dict]:
    if not path.exists():
        return []
    found = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            found.append(json.loads(line))
        except ValueError:
            continue
    return [x for x in found if isinstance(x, dict)]


def _jsonl(rows: list[dict]) -> str:
    return "".join(json.dumps(r) + "\n" for r in rows)


def _git(folder: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, check=True).stdout.strip()


async def _docker(*args: str, check: bool = True, env: dict[str, str] | None = None) -> str:
    process = await asyncio.create_subprocess_exec("docker", *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT, env=env)
    output, _ = await process.communicate()
    text = output.decode(errors="replace")
    if check and process.returncode != 0:
        raise RuntimeError(f"docker {args[0]} failed: {text.strip()[-300:]}")
    return text
