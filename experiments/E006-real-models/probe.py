#!/usr/bin/env python3
"""What do the real models do? Free GLM's reliability, Neon's cache, and Neon taking over a conversation GLM started.

    .venv/bin/python experiments/E006-real-models/probe.py

Costs about 5 cents. Keys are read from .env and never written to the result.
"""

import asyncio
import json
import os
import time
import uuid
from pathlib import Path

import httpx2

from harness.__main__ import read_env_file

HERE = Path(__file__).resolve().parent
read_env_file(HERE.parents[1] / ".env")
URL = "https://openrouter.ai/api/v1/chat/completions"
GLM, NEON = "z-ai/glm-5.3:free", "google/gemini-4-neon"
TOOLS = [{"type": "function", "function": {"name": "read", "description": "Read a file", "parameters": {
    "type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}]
MARK = {"cache_control": {"type": "ephemeral"}}


async def ask(http: httpx2.AsyncClient, model: str, messages: list[dict], effort: str = "low", **more) -> dict:
    started = time.monotonic()
    try:
        r = await http.post(URL, json={"model": model, "messages": messages, "tools": TOOLS, "max_tokens": 600,
                                       "reasoning": {"effort": effort}, "usage": {"include": True}} | more,
                            headers={"Authorization": f"Bearer {os.environ['OPEN_ROUTER_API_KEY']}"})
        body = r.json()
        status = r.status_code
    except (httpx2.HTTPError, ValueError) as e:
        return {"status": type(e).__name__, "seconds": round(time.monotonic() - started, 1)}
    out = {"status": status, "seconds": round(time.monotonic() - started, 1), "provider": body.get("provider")}
    if error := body.get("error"):
        return out | {"error": json.dumps(error)[:400]}
    usage, message = body["usage"], body["choices"][0]["message"]
    return out | {"prompt": usage["prompt_tokens"], "cached": (usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
                  "cache_written": (usage.get("prompt_tokens_details") or {}).get("cache_write_tokens"),
                  "output": usage["completion_tokens"], "usd": usage.get("cost"), "finish": body["choices"][0]["finish_reason"],
                  "tool_calls": len(message.get("tool_calls") or []), "_message": message}


def long_text(words: int) -> str:
    return " ".join(f"Rule {i}: an item of kind {i % 17} may be kept {i % 30} days." for i in range(words // 12))


def system(text: str, marked: bool) -> dict:
    return {"role": "system", "content": [{"type": "text", "text": text} | (MARK if marked else {})]}


async def main() -> None:
    result: dict = {"run_at": time.strftime("%Y-%m-%d %H:%M %Z")}
    async with httpx2.AsyncClient(timeout=180) as http:
        read = [{"role": "system", "content": "You are a coding agent. Use the read tool before answering."},
                {"role": "user", "content": "Read add.mjs, then say what add() returns."}]
        first = [await ask(http, GLM, read) for _ in range(6)]
        burst = await asyncio.gather(*(ask(http, GLM, read) for _ in range(8)))
        result["free GLM, one at a time"], result["free GLM, 8 at once"] = first, list(burst)

        for name, marked in (("Neon, no cache marks", False), ("Neon, cache marks as Pi sends them", True)):
            text = f"Run {uuid.uuid4()}. " + long_text(3300)
            turn = [system(text, marked), {"role": "user", "content": [{"type": "text", "text": "Say OK."} | (MARK if marked else {})]}]
            one = await ask(http, NEON, turn)
            await asyncio.sleep(3)
            more = [*turn, {"role": "assistant", "content": "OK."},
                    {"role": "user", "content": [{"type": "text", "text": "Say OK again."} | (MARK if marked else {})]}]
            result[name] = [one, await ask(http, NEON, more)]

        # GLM's tool call, without GLM's hidden reasoning (Pi drops it at a switch), continued by Neon.
        source = next((r for r in [*first, *burst] if r.get("tool_calls")), None)
        if source:
            call = source["_message"]["tool_calls"][0]
            result["Neon continues after GLM's tool call"] = await ask(http, NEON, [
                *read, {"role": "assistant", "content": "", "tool_calls": [call]},
                {"role": "tool", "tool_call_id": call["id"], "content": "export const add = (a, b) => a + b;"}])
    clean = json.loads(json.dumps(result, default=str))

    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k != "_message"}
        return [strip(v) for v in x] if isinstance(x, list) else x

    clean = strip(clean)
    (HERE / "probe.json").write_text(json.dumps(clean, indent=1) + "\n")
    for name, rows in clean.items():
        print(name)
        for row in rows if isinstance(rows, list) else [rows]:
            print("   ", row)


if __name__ == "__main__":
    asyncio.run(main())
