import asyncio
import contextlib
import logging
import os
import sys
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path

import httpx2


PASSED_ON = ("PATH", "LANG", "LC_ALL", "TMPDIR", "SSL_CERT_FILE", "SSL_CERT_DIR")


log = logging.getLogger("harness.deploy")


class DeployError(Exception):
    pass


@dataclass
class ProductDeployment:
    product_id: str
    version: str
    url: str
    process: asyncio.subprocess.Process
    db_path: Path
    repo_path: Path


class ProcessManager:
    def __init__(self, data_root: Path, *, python_bin: str = sys.executable, restarts: int = 5, restart_pause_s: float = 0.5,
                 model_patience_s: float | None = None):
        self.data_root = data_root
        self.python_bin = python_bin
        self.restarts = restarts
        self.restart_pause_s = restart_pause_s
        self.model_patience_s = model_patience_s
        self._running: dict[tuple[str, str], ProductDeployment] = {}
        self._watching: dict[tuple[str, str], asyncio.Task[None]] = {}

    def deployment(self, product_id: str, version: str) -> ProductDeployment | None:
        return self._running.get((product_id, version))

    async def start(
        self,
        *,
        product_id: str,
        version: str,
        repo_path: Path,
        world_mcp_url: str,
        app_token: str,
        model_url: str = "",
        model_key: str = "",
        model_names: tuple[str, ...] = (),
        ready_timeout_s: float = 20.0,
        port: int = 0,
        runs_as: str = "",
    ) -> ProductDeployment:
        """`runs_as` is the version of the rules that the app answers to, where it differs from the name of the build: a repair of a live
        version runs beside it under its own name and the same rules, so that the state that the first one saved still counts."""
        key = (product_id, version)
        if key in self._running:
            await self.stop(product_id, version)

        async def launch(at: int) -> ProductDeployment:
            return await self._launch(product_id, version, repo_path, world_mcp_url, app_token, model_url, model_key, model_names, ready_timeout_s, at,
                                      runs_as or version)

        deployed = self._running[key] = await launch(port)
        self._watching[key] = asyncio.create_task(self._keep_up(key, launch, httpx2.URL(deployed.url).port))
        return deployed

    async def _keep_up(self, key: tuple[str, str], launch: Callable[[int], Awaitable[ProductDeployment]], port: int) -> None:
        """An app that stops by itself comes back at the same address, so the requests that wait for it find it."""
        for n in range(self.restarts):
            await self._running[key].process.wait()
            log.error("%s version %s stopped by itself, starting it again", *key)
            await asyncio.sleep(self.restart_pause_s * 2**n)
            with contextlib.suppress(DeployError):
                self._running[key] = await launch(port)

    async def _launch(self, product_id: str, version: str, repo_path: Path, world_mcp_url: str, app_token: str, model_url: str, model_key: str,
                      model_names: tuple[str, ...], ready_timeout_s: float, port: int, runs_as: str) -> ProductDeployment:
        product_dir = self.data_root / product_id
        product_dir.mkdir(parents=True, exist_ok=True)
        db_path = product_dir / "product.db"
        trace_path = product_dir / f"steps-v{version}.jsonl"
        ready_file = product_dir / f"ready-v{version}-{uuid.uuid4().hex[:8]}.txt"
        env = {
            **{name: os.environ[name] for name in PASSED_ON if name in os.environ},
            "PYTHONPATH": str(repo_path),
            # Python takes old compiled code for new when a file has the same size and second, and then version 2 runs version 1.
            "PYTHONPYCACHEPREFIX": str(product_dir / "compiled"),
            "WORLD_MCP_URL": world_mcp_url,
            "APP_TOKEN": app_token,
        }
        if model_url and model_names:
            env["PRODUCT_MODEL_URL"] = model_url
            env["PRODUCT_MODEL_KEY"] = model_key
            env["PRODUCT_MODELS"] = ",".join(model_names)
            if self.model_patience_s is not None:
                env["PRODUCT_MODEL_PATIENCE_S"] = str(self.model_patience_s)
        output = product_dir / f"output-v{version}.log"
        with output.open("ab") as printed:
            proc = await asyncio.create_subprocess_exec(
                self.python_bin, "-m", "base",
                "--app", "app:handle",
                "--db", str(db_path),
                "--version", runs_as,
                "--product-id", product_id,
                "--port", str(port),
                "--trace", str(trace_path),
                "--ready-file", str(ready_file),
                cwd=repo_path,
                env=env,
                stdout=printed,
                stderr=printed,
            )
        try:
            url = await self._wait_ready(proc, ready_file, output, ready_timeout_s)
            await self._check_health(url, runs_as)
        except BaseException:
            await self._terminate(proc)
            ready_file.unlink(missing_ok=True)
            raise
        ready_file.unlink(missing_ok=True)
        return ProductDeployment(product_id, version, url, proc, db_path, repo_path)

    async def stop(self, product_id: str, version: str) -> None:
        if watching := self._watching.pop((product_id, version), None):
            watching.cancel()
            await asyncio.gather(watching, return_exceptions=True)
        deployed = self._running.pop((product_id, version), None)
        if deployed is not None:
            await self._terminate(deployed.process)

    async def retire_other_versions(self, product_id: str, keep_version: str) -> None:
        old = [ver for pid, ver in list(self._running) if pid == product_id and ver != keep_version]
        for ver in old:
            await self.stop(product_id, ver)

    async def close(self) -> None:
        for pid, ver in list(self._running):
            await self.stop(pid, ver)

    async def _wait_ready(self, proc: asyncio.subprocess.Process, ready_file: Path, output: Path, timeout_s: float) -> str:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if ready_file.exists():
                url = ready_file.read_text(encoding="utf-8").strip()
                if url:
                    return url
            if proc.returncode is not None:
                err = output.read_text(errors="replace").strip()[-500:]
                raise DeployError(f"product exited with code {proc.returncode} before becoming ready: {err}")
            await asyncio.sleep(0.05)
        raise DeployError(f"product did not become ready within {timeout_s:g}s")

    async def _check_health(self, url: str, version: str) -> None:
        try:
            async with httpx2.AsyncClient(timeout=5.0) as http:
                resp = await http.get(f"{url}/health")
        except httpx2.HTTPError as exc:
            raise DeployError(f"health check failed: {type(exc).__name__}") from exc
        if resp.status_code != 200:
            raise DeployError(f"health check returned HTTP {resp.status_code}")
        data = resp.json()
        if not data.get("ok") or data.get("version") != version:
            raise DeployError(f"health check returned unexpected body: {data}")

    @staticmethod
    async def _terminate(proc: asyncio.subprocess.Process) -> None:
        if proc.returncode is not None:
            return
        proc.terminate()
        try:
            await asyncio.wait_for(proc.wait(), timeout=5.0)
        except TimeoutError:
            proc.kill()
            await proc.wait()
