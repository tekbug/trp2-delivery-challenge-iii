import asyncio
import os
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

import httpx2


PASSED_ON = ("PATH", "LANG", "LC_ALL", "TMPDIR", "SSL_CERT_FILE", "SSL_CERT_DIR")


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
    def __init__(self, data_root: Path, *, python_bin: str = sys.executable):
        self.data_root = data_root
        self.python_bin = python_bin
        self._running: dict[tuple[str, str], ProductDeployment] = {}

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
    ) -> ProductDeployment:
        key = (product_id, version)
        if key in self._running:
            await self.stop(product_id, version)
        product_dir = self.data_root / product_id
        product_dir.mkdir(parents=True, exist_ok=True)
        db_path = product_dir / "product.db"
        trace_path = product_dir / f"steps-v{version}.jsonl"
        ready_file = product_dir / f"ready-v{version}-{uuid.uuid4().hex[:8]}.txt"
        env = {
            **{name: os.environ[name] for name in PASSED_ON if name in os.environ},
            "PYTHONPATH": str(repo_path),
            "WORLD_MCP_URL": world_mcp_url,
            "APP_TOKEN": app_token,
        }
        if model_url and model_names:
            env["PRODUCT_MODEL_URL"] = model_url
            env["PRODUCT_MODEL_KEY"] = model_key
            env["PRODUCT_MODELS"] = ",".join(model_names)
        output = product_dir / f"output-v{version}.log"
        with output.open("wb") as log:
            proc = await asyncio.create_subprocess_exec(
                self.python_bin, "-m", "base",
                "--app", "app:handle",
                "--db", str(db_path),
                "--version", version,
                "--product-id", product_id,
                "--port", "0",
                "--trace", str(trace_path),
                "--ready-file", str(ready_file),
                cwd=repo_path,
                env=env,
                stdout=log,
                stderr=log,
            )
        try:
            url = await self._wait_ready(proc, ready_file, output, ready_timeout_s)
            await self._check_health(url, version)
        except BaseException:
            await self._terminate(proc)
            ready_file.unlink(missing_ok=True)
            raise
        ready_file.unlink(missing_ok=True)
        deployed = ProductDeployment(product_id, version, url, proc, db_path, repo_path)
        self._running[key] = deployed
        return deployed

    async def stop(self, product_id: str, version: str) -> None:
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
