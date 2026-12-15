import asyncio
import json
import os
import subprocess
import tempfile
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from .memory import NAME as MEMORY_FILE
from .memory import ModelMemory
from .models import Upstream
from .orders import OrderRun, without_secrets
from .store import StageWork

IMAGE = "copperline/pi-dev:1.8.0"
PYTHON_IMAGE = "vdh/pi-builder:1.8.0"
BOX = Path(__file__).resolve().with_name("box")
STOPPED_BY_A_PERSON = "stopped by a person"
CALLED_OFF = "called off: its work can no longer be used"
LEEWAY_S = 30
BOX_PREFIX = "vdh-"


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
    def __init__(self, *, router: Path, upstream: Upstream, memory: ModelMemory, keep: Path, stop_file: Path,
                 image: str = IMAGE, poll_s: float = 0.5, quiet_s: float = 60):
        self.router = router
        self.upstream = upstream
        self.memory = memory
        self.keep = keep
        self.stop_file = stop_file
        self.image = image
        self.poll_s = poll_s
        self.quiet_s = quiet_s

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
                (out / "prompt.txt").write_text(stage.prompt)
                lent_at_s = time.time()
                self.memory.lend(out)
                box = f"vdh-{uuid.uuid4().hex[:10]}"
                ended = await self._box(box, stage, product, out, log, partial(run.spent, work))
                learned = self.memory.take_back(out / MEMORY_FILE, lent_at_s)
                evidence = _evidence(out, log, product)
                work.outcome, work.note = judge(ended, evidence, stage.most_usd)
                work.cost_usd = evidence.usd
                work.tokens_in = sum(c.get("prompt") or 0 for c in evidence.calls)
                work.tokens_out = sum(c.get("output") or 0 for c in evidence.calls)
                _git(product, "add", "-A")
                diff = _git(product, "diff", "--cached")
                if work.outcome == "passed" or (diff and work.note.startswith(RAN_OUT)):
                    _git(product, "-c", "user.name=Verified Delivery Harness", "-c", "user.email=harness@invalid", "commit", "-qm",
                         f"{stage.name}: {stage.prompt.strip().splitlines()[0][:72]}")
                    work.commit_sha = _git(product, "rev-parse", "HEAD")
                else:
                    _git(product, "reset", "-q", "--hard", base)
                    _git(product, "clean", "-qfd")
                summary = {"stage": stage.name, "box": box, "outcome": work.outcome, "note": work.note, "ended": ended, "usd": work.cost_usd,
                           "most_usd": stage.most_usd, "seconds": round(time.monotonic() - started), "calls": len(evidence.calls),
                           "refused_calls": sum(c.get("status") != 200 for c in evidence.calls), "memory_lines_kept": learned,
                           "commit": work.commit_sha, "pi_exit": (out / "exit").read_text().strip() if (out / "exit").exists() else None}
                self._save(run, stage, out, evidence, diff, summary)
        return work

    async def _box(self, name: str, stage: AgentStage, product: Path, out: Path, log: Path, spent: Callable[[float], None]) -> str:
        gateway, builder = f"{name}-gateway", f"{name}-builder"
        try:
            await _docker("network", "create", "--internal", name)
            await _docker("run", "-d", "--name", gateway, "--network", "bridge", "-e", "UPSTREAM_KEY", "-e", f"UPSTREAM_URL={self.upstream.url}",
                          "-e", "PRICES=/router/prices.json", "-e", f"LIFETIME_S={stage.seconds + LEEWAY_S}", "-e", f"QUIET_S={self.quiet_s}", "-v", f"{BOX}:/box:ro", "-v", f"{self.router}:/router:ro", "-v", f"{log}:/log",
                          "--entrypoint", "node", self.image, "/box/gateway.mjs", "/log/gateway.jsonl", str(stage.most_usd), *stage.models,
                          env={**os.environ, "UPSTREAM_KEY": self.upstream.key})
            await _docker("network", "connect", "--alias", "gateway", name, gateway)
            await self._until_ready(gateway)
            await _docker("run", "-d", "--name", builder, "--network", name, "-e", "GATEWAY=http://gateway:8080/v1",
                          "-e", f"ROUTER_CEILING_USD={stage.most_usd}", "-e", f"PI_PROVIDER={stage.provider}", "-e", f"PI_MODEL={stage.model}",
                          "-e", f"PI_THINKING={stage.thinking}", "-e", f"STAGE_SECONDS={stage.seconds + LEEWAY_S}", "-v", f"{BOX}:/box:ro", "-v", f"{self.router}:/router:ro",
                          "-v", f"{product}:/work", "-v", f"{out}:/out", "--entrypoint", "sh", self.image, "/box/build.sh")
            return await self._watch(builder, stage.seconds, stage.is_off, log / "gateway.jsonl", spent)
        finally:
            await _docker("rm", "-f", builder, gateway, check=False)
            await _docker("network", "rm", name, check=False)

    async def _until_ready(self, gateway: str) -> None:
        for _ in range(100):
            if "ready" in await _docker("logs", gateway):
                return
            await asyncio.sleep(0.1)
        raise RuntimeError("the model gateway did not start")

    async def _watch(self, builder: str, seconds: int, is_off: Callable[[], bool], calls: Path, spent: Callable[[float], None]) -> str:
        waiting = asyncio.ensure_future(_docker("wait", builder))
        give_up_at = time.monotonic() + seconds
        try:
            while True:
                done, _ = await asyncio.wait({waiting}, timeout=self.poll_s)
                if usd := [c.get("usd") or 0 for c in _lines(calls)]:
                    spent(sum(usd) + max(usd))
                if done:
                    return "finished"
                if self.stop_file.exists():
                    await _docker("kill", builder, check=False)
                    return STOPPED_BY_A_PERSON
                if is_off():
                    await _docker("kill", builder, check=False)
                    return CALLED_OFF
                if time.monotonic() > give_up_at:
                    await _docker("kill", builder, check=False)
                    return f"ran past its {seconds} seconds"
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
