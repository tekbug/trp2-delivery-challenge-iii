"""First contact: learn what Sim Hours really offers before building anything for it.

`look` records the world's tools and its `view`, then waits. The order stays open, so a later start of the harness with
a real pipeline picks it up. `contract_check` goes on to release a stand-in that takes no action at all, so the whole
path is exercised without a product.
"""

import asyncio
import json
import subprocess
from pathlib import Path
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from .contract import Release
from .orders import OrderRun, Pipeline, without_secrets
from .world import WorldError, entering

ROOT = Path(__file__).resolve().parent.parent


async def _take_no_action(request: Request) -> JSONResponse:
    body = await request.json()
    return JSONResponse({"status": "deferred",
                         "summary": f"No product is built yet, so nothing was done with this {body['kind']}."})


stand_in = Starlette(routes=[Route("/deliver", _take_no_action, methods=["POST"])])


async def _record(run: OrderRun, folder: Path) -> None:
    order = run.order
    run.at("discovering", "first contact", "Reading the world's tools.")
    seen: dict[str, Any] = {
        "order": {"kind": order.kind, "client_name": order.client_name, "request_text": order.request_text,
                  "virtual_now": order.virtual_now, "product_id": order.product_id,
                  "model_gateway_fields": sorted(order.model_gateway or {}), "world_fields": sorted(order.world.model_dump())}}
    for name, token in (("factory", order.world.factory_token), ("app", order.world.app_token)):
        async with entering(order.world.mcp_url, token) as world:
            seen[name] = {"protocol": world.protocol, "tools": await world.tools()}
            try:
                seen[name]["view"] = await world.call("view")
            except WorldError as e:
                seen[name]["view_error"] = str(e)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{order.run_id}--{order.order_id}.json".replace("/", "_")
    path.write_text(without_secrets(json.dumps(seen, indent=2, ensure_ascii=False), order) + "\n")
    run.at("discovering", "first contact", f"Recorded {len(seen['factory']['tools'])} factory tools and"
                                           f" {len(seen['app']['tools'])} app tools.")


def look(folder: Path) -> Pipeline:
    async def pipeline(run: OrderRun) -> None:
        await _record(run, folder)
        await asyncio.Event().wait()

    return pipeline


def contract_check(folder: Path, stand_in_url: str) -> Pipeline:
    async def pipeline(run: OrderRun) -> None:
        await _record(run, folder)
        order = run.order
        is_change = order.kind == "change"
        release = Release(product_id=order.product_id, version="0-stand-in-change" if is_change else "0-stand-in",
                          repo_url="https://github.com/tekbug/trp2-delivery-challenge-iii", commit_sha=harness_commit(),
                          notes="Contract check only. No product was built: this stand-in takes no action.")
        run.at("deploying", "stand-in")
        run.go_live(release, stand_in_url)
        async with entering(order.world.mcp_url, order.world.factory_token) as world:
            if is_change:
                await world.call("report_change_live", order_id=order.order_id, version=release["version"],
                                 commit_sha=release["commit_sha"])
            else:
                await world.call("mark_build_complete", order_id=order.order_id, release=dict(release))

    return pipeline


def harness_commit() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
