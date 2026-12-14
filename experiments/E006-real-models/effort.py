#!/usr/bin/env python3
"""Does changing Neon's effort lose its cache? Three long prompts, each asked at low, low, high, low. About 13 cents.

The second low call is the control: if it is cached and the high one is not, the effort is the cause.
"""

import asyncio
import json
import uuid
from pathlib import Path

import httpx2
import probe


async def one(http: httpx2.AsyncClient) -> list[dict]:
    turn = [probe.system(f"Run {uuid.uuid4()}. " + probe.long_text(3300), False), {"role": "user", "content": "Say OK."}]
    rows = []
    for effort in ("low", "low", "high", "low"):
        r = await probe.ask(http, probe.NEON, turn, effort=effort)
        rows.append({"effort": effort} | {k: r.get(k) for k in ("status", "prompt", "cached", "usd")})
        await asyncio.sleep(4)
    return rows


async def main() -> None:
    async with httpx2.AsyncClient(timeout=180) as http:
        runs = await asyncio.gather(*(one(http) for _ in range(3)))
    Path(__file__).with_name("effort.json").write_text(json.dumps(runs, indent=1) + "\n")
    for run in runs:
        print([(r["effort"], r["cached"], r["usd"]) for r in run])


asyncio.run(main())
