#!/usr/bin/env python3

import asyncio
import json
import os
import time
from pathlib import Path

import httpx2

from harness.__main__ import read_env_file
from harness.discovery import INTERVIEWER, NextQuestions

HERE = Path(__file__).resolve().parent
read_env_file(HERE.parents[1] / ".env")
PROMPT = ("The client: Corner Bakery\n\nTheir people:\n- eva: Eva, owner\n- tim: Tim, baker\n\nThe services the app may use:\n- orders_get: One order.\n\n"
          "The request:\n0.1 We want software that answers cake orders by email.\n\nYou may ask 4 questions. What do you ask next?")
CASES = [("z-ai/glm-5.3:free", "low", None), ("z-ai/glm-5.3", "low", {"only": ["z-ai"], "allow_fallbacks": False}),
         ("google/gemini-4-neon", "low", None), ("google/gemini-4-neon", "minimal", None),
         *[("google/gemini-4-neon", "low", {"only": ["google-ai-studio/flex"], "allow_fallbacks": False})] * 4]


async def one(http: httpx2.AsyncClient, model: str, effort: str, provider: dict | None) -> dict:
    body = {"model": model, "messages": [{"role": "system", "content": INTERVIEWER}, {"role": "user", "content": PROMPT}], "max_tokens": 3000,
            "reasoning": {"effort": effort}, "usage": {"include": True}, "response_format": {"type": "json_schema", "json_schema": {
                "name": "NextQuestions", "strict": True, "schema": NextQuestions.model_json_schema()}}} | ({"provider": provider} if provider else {})
    started = time.monotonic()
    r = await http.post("https://openrouter.ai/api/v1/chat/completions", json=body, headers={"Authorization": f"Bearer {os.environ['OPEN_ROUTER_API_KEY']}"})
    row = {"model": model, "effort": effort, "provider_asked": provider, "status": r.status_code, "seconds": round(time.monotonic() - started, 1)}
    reply = r.json()
    if r.status_code != 200 or "error" in reply:
        return row | {"error": json.dumps(reply.get("error"))[:300]}
    usage, text = reply["usage"], reply["choices"][0]["message"].get("content") or ""
    try:
        fits = len(NextQuestions.model_validate_json(text).questions)
    except ValueError as e:
        fits = f"does not fit: {str(e)[:120]}"
    return row | {"provider": reply.get("provider"), "prompt": usage["prompt_tokens"], "output": usage["completion_tokens"],
                  "thinking": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"), "usd": usage.get("cost"), "questions": fits}


async def main() -> None:
    async with httpx2.AsyncClient(timeout=180) as http:
        rows = [await one(http, *case) for case in CASES]
    (HERE / "probe.json").write_text(json.dumps({"run_at": time.strftime("%Y-%m-%d %H:%M %Z"), "rows": rows}, indent=1) + "\n")
    for row in rows:
        print({k: v for k, v in row.items() if k != "provider_asked"}, "flex" if "flex" in str(row["provider_asked"]) else "")


asyncio.run(main())
