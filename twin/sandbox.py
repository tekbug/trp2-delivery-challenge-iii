"""A sandbox like the one Sim Hours describes: our image, one metered model service with one key, and one git remote."""

import asyncio
import os
import secrets
import subprocess
from contextlib import asynccontextmanager
from pathlib import Path

import httpx2
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response, StreamingResponse
from starlette.routing import Route

from harness.__main__ import ROOT, read_env_file
from harness.models import GLM, GLM_FREE, NEON, OPUS_MODEL
from harness.serve import serving

IMAGE = "vdh/harness:sandbox"
NAME = "vdh-sandbox"
PORT = 9000
BUDGET_USD = 1.5
OPENROUTER, ANTHROPIC = "https://openrouter.ai/api/v1", "https://api.anthropic.com/v1"


def for_the_box(url: str) -> str:
    return url.replace("127.0.0.1", "host.docker.internal")


class ModelService:
    """Passes a call on to the real service with our own key, which the harness in the sandbox never sees."""

    def __init__(self, models: tuple[str, ...] = (GLM_FREE.model, GLM.model, NEON.model, OPUS_MODEL)):
        self.key = secrets.token_hex(16)
        self.models = models
        self.app = Starlette(routes=[Route("/openai/v1/models", self._list), Route("/openai/v1/chat/completions", self._openai, methods=["POST"]),
                                     Route("/anthropic/v1/messages", self._anthropic, methods=["POST"])])

    async def _list(self, _: Request) -> Response:
        return JSONResponse({"object": "list", "data": [{"id": m, "object": "model"} for m in self.models]})

    async def _openai(self, request: Request) -> Response:
        return await self._pass_on(request, f"{OPENROUTER}/chat/completions", {"authorization": f"Bearer {os.environ['OPEN_ROUTER_API_KEY']}"})

    async def _anthropic(self, request: Request) -> Response:
        return await self._pass_on(request, f"{ANTHROPIC}/messages", {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})

    async def _pass_on(self, request: Request, url: str, headers: dict[str, str]) -> Response:
        if self.key not in (request.headers.get("x-api-key"), request.headers.get("authorization", "").removeprefix("Bearer ")):
            return JSONResponse({"error": {"message": "unknown key", "code": 401}}, status_code=401)
        http = httpx2.AsyncClient(timeout=600)
        answer = await http.send(http.build_request("POST", url, content=await request.body(), headers=headers | {"content-type": "application/json"}), stream=True)

        async def parts():
            try:
                async for part in answer.aiter_bytes():
                    yield part
            finally:
                await answer.aclose()
                await http.aclose()

        return StreamingResponse(parts(), answer.status_code, media_type=answer.headers.get("content-type"))


@asynccontextmanager
async def in_the_sandbox(mode: str, work: Path, secret: str):
    """Yields the running container as a process, and copies its work folder out at the end."""
    remote = work / "remote" / "products.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    name = f"{NAME}-{secrets.token_hex(3)}"
    read_env_file(ROOT / ".env")
    service = ModelService()
    async with serving(service.app) as models:
        settings = {"PORT": PORT, "SIMHOURS_WORKDIR": "/work", "SIMHOURS_REGISTRATION_SECRET": secret,
                    "SIMHOURS_MODEL_OPENAI_BASE_URL": for_the_box(f"{models}/openai/v1"), "SIMHOURS_MODEL_ANTHROPIC_BASE_URL": for_the_box(f"{models}/anthropic"),
                    "SIMHOURS_MODEL_API_KEY": service.key, "SIMHOURS_BUDGET_USD": BUDGET_USD, "SIMHOURS_GIT_REMOTE": "/remote/products.git"}
        # The secrets go in by name, so that no list of processes shows them.
        process = await asyncio.create_subprocess_exec(
            "docker", "run", "--name", name, "--platform", "linux/amd64", "-p", f"127.0.0.1::{PORT}", "-v", f"{remote.parent}:/remote",
            *(x for key in settings for x in ("-e", key)), IMAGE, mode,
            env=os.environ | {k: str(v) for k, v in settings.items()}, stdout=(log := (work / "harness.log").open("w")), stderr=log)
        try:
            yield process, await _address(name)
        finally:
            for step in (("stop", "-t", "20", name), ("cp", f"{name}:/work/.", str(work)), ("rm", "-f", name)):
                subprocess.run(["docker", *step], capture_output=True, check=False)
            await process.wait()


async def _address(name: str) -> str:
    for _ in range(100):
        told = subprocess.run(["docker", "port", name, str(PORT)], capture_output=True, text=True, check=False)
        if told.returncode == 0 and told.stdout.strip():
            return f"http://{told.stdout.splitlines()[0]}"
        await asyncio.sleep(0.2)
    raise RuntimeError("the sandbox's container did not start")
