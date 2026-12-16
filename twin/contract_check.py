from dataclasses import replace
from typing import Any

import httpx2

from .caller import OverHttps, calling
from .halden import CHANGE, EXAMPLES, TEN_EXAMPLES
from .relay import RelayServer
from .run import Run
from .scenario import Change

SCENARIO = replace(TEN_EXAMPLES, name="contract-check", cases=tuple(EXAMPLES[:2]), change=Change(15, CHANGE),
                   description="Two tickets and a change, to exercise every tool. Results on the tickets do not count.")


async def contract_check(sim: RelayServer | OverHttps, door_url: str, secret: str, say=lambda text: None, **options: Any) -> dict[str, Any]:
    run = Run(SCENARIO, sim, shift_s=5, build_timeout_s=300, change_timeout_s=300, quiet_s=1, settle_s=30, order_note=say, **options)
    report = await run.play()
    checks: dict[str, bool] = {
        "no call broke the contract or was late": not report["problems"],
        "the build was marked complete": report["release"] is not None,
        "every delivery was answered": report["deliveries"]["sent"] >= 2 and report["deliveries"]["missed"] == 0,
        "the change was reported live": bool(report["change"]["reported_live"])}
    async with httpx2.AsyncClient() as http:
        checks["an unsigned call is refused"] = (await http.post(door_url, json={})).status_code in (401, 403)

    def check(name: str, ok: bool) -> None:
        checks[name] = checks.get(name, True) and ok

    for mode in ("auto", "legacy"):
        async with calling(door_url, secret, mode) as door:
            described = await door.call("describe")
            check(f"describe is complete over MCP {door.protocol}", all(
                key in described for key in ("contract_version", "name", "version", "repo_url", "harnesses", "models")))
            again = await door.call("submit_order", order_id=f"{SCENARIO.name}-build", run_id=run.run_id, kind="new_product",
                                   client_name=SCENARIO.client_name, request_text=SCENARIO.request_text,
                                   virtual_now=SCENARIO.starts_at.isoformat(),
                                   world={"mcp_url": "http://127.0.0.1:9/mcp", "factory_token": "x", "app_token": "x", "expires_at": ""})
            check("the same order twice gets the same answer", again == {"accepted": True, "product_id": run.product_id, "message": "Accepted."})
            status = await door.call("order_status", order_id=f"{SCENARIO.name}-build")
            check("order_status still says live, with its release", status["state"] == "live" and isinstance(status.get("release"), str))
            if first := next((e for e in run.log if e["answer"]), None):
                repeat = await door.call("deliver", product_id=run.product_id, request_id=first["request_id"], kind=first["kind"],
                                        virtual_now=first["virtual_now"], payload={})
                check("the same request twice returns the first result", repeat == first["answer"])
    return {"source": report["source"], "run_id": run.run_id, "passed": all(checks.values()), "checks": checks,
            "problems": report["problems"]}
