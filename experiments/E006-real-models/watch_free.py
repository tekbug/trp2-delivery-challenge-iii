#!/usr/bin/env python3
"""How often does the free GLM answer? One tiny call every two minutes, one JSON line each. Free. Stops by itself after 45."""

import asyncio
import json
import time
from pathlib import Path

import httpx2

import probe  # noqa: F401  (reads the key from .env)


async def main() -> None:
    out = Path(__file__).with_name("free_glm.jsonl")
    async with httpx2.AsyncClient(timeout=100) as http:
        for _ in range(45):
            r = await probe.ask(http, probe.GLM, [{"role": "user", "content": "Read add.mjs with the tool."}])
            r = {k: v for k, v in r.items() if k in ("status", "seconds", "tool_calls")}
            with out.open("a") as f:
                f.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S")} | r) + "\n")
            await asyncio.sleep(120)


if __name__ == "__main__":
    asyncio.run(main())
