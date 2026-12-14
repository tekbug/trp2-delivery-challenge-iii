#!/usr/bin/env python3
"""Can Neon take over from GLM, does changing its effort lose its cache, and does Opus answer as judge? About 5 cents."""

import asyncio
import json
import os
import uuid
from pathlib import Path

import httpx2
import probe

PAID = "z-ai/glm-5.3"
PINNED = {"provider": {"only": ["z-ai"], "allow_fallbacks": False}}


def replay(message: dict, hidden: bool) -> dict:
    kept = {"role": "assistant", "content": message.get("content") or "", "tool_calls": message.get("tool_calls")}
    if hidden and message.get("reasoning_details"):
        kept["reasoning_details"] = message["reasoning_details"]
    return kept


def answer(call: dict) -> dict:
    return {"role": "tool", "tool_call_id": call["id"], "content": "export const add = (a, b) => a + b;"}


async def main() -> None:
    result = {}
    async with httpx2.AsyncClient(timeout=180) as http:
        start = [{"role": "system", "content": "You are a coding agent. Use the read tool before answering."},
                 {"role": "user", "content": "Read add.mjs, then say what add() returns."}]
        glm = await probe.ask(http, PAID, start, **PINNED)
        result["paid GLM reads"] = glm
        taken = [*start, replay(glm["_message"], hidden=False), *map(answer, glm["_message"]["tool_calls"])]
        result["Neon takes over from GLM"] = await probe.ask(http, probe.NEON, taken)
        result["GLM goes on by itself"] = await probe.ask(http, PAID, [*start, replay(glm["_message"], True), *map(answer, glm["_message"]["tool_calls"])], **PINNED)

        neon = await probe.ask(http, probe.NEON, start)
        result["Neon reads"] = neon
        if neon.get("tool_calls"):
            done = [*start, replay(neon["_message"], hidden=False), *map(answer, neon["_message"]["tool_calls"])]
            result["GLM takes over from Neon"] = await probe.ask(http, PAID, done, **PINNED)

        turn = [probe.system(f"Run {uuid.uuid4()}. " + probe.long_text(3300), False), {"role": "user", "content": "Say OK."}]
        result["effort low"] = await probe.ask(http, probe.NEON, turn, effort="low")
        await asyncio.sleep(3)
        result["same prompt, effort high"] = await probe.ask(http, probe.NEON, turn, effort="high")

        r = await http.post("https://api.anthropic.com/v1/messages", headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                            json={"model": "claude-opus-5-5", "max_tokens": 200, "messages": [{"role": "user", "content": "Reply with the word ready."}]})
        body = r.json()
        result["Opus, the judge"] = {"status": r.status_code, "usage": {k: body["usage"][k] for k in ("input_tokens", "output_tokens")}} if r.status_code == 200 else {"status": r.status_code, "error": body.get("error")}
    clean = {k: {a: b for a, b in v.items() if a != "_message"} for k, v in result.items()}
    Path(__file__).with_name("switch.json").write_text(json.dumps(clean, indent=1) + "\n")
    for k, v in clean.items():
        print(k, v)


asyncio.run(main())
