import asyncio
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2
from pydantic import BaseModel, ValidationError

CHARS_PER_TOKEN_AT_LEAST = 3


@dataclass(frozen=True)
class Upstream:
    url: str
    key: str = field(repr=False)


@dataclass(frozen=True)
class Offer:
    model: str
    providers: tuple[str, ...] = ()
    share_of_list_price: float = 1.0


GLM_FREE = Offer("z-ai/glm-5.3:free")
GLM = Offer("z-ai/glm-5.3", ("z-ai",))
NEON = Offer("google/gemini-4-neon", ("google-ai-studio", "google-vertex/global"))
NEON_NOT_URGENT = Offer("google/gemini-4-neon", ("google-ai-studio/flex",), 0.5)


class ModelFailed(Exception):
    pass


class OutOfMoney(Exception):
    pass


@dataclass
class Purse:
    limit_usd: float
    calls: list[dict[str, Any]] = field(default_factory=list)

    @property
    def spent_usd(self) -> float:
        return round(sum(c["usd"] for c in self.calls), 6)

    def tokens(self, kind: str) -> int:
        return sum(c.get(kind) or 0 for c in self.calls)


class MeteredModel:
    def __init__(self, upstream: Upstream, offer: Offer, prices: Path, purse: Purse, *, effort: str = "low", seconds: float = 240,
                 tries: int = 3, pause_s: float = 2.0):
        self.upstream = upstream
        self.offer = offer
        self.purse = purse
        self.effort = effort
        self.seconds = seconds
        self.tries = tries
        self.pause_s = pause_s
        per_million = json.loads(prices.read_text())["models"][f"openrouter/{offer.model}"]["usd"]
        self._usd = {kind: price * offer.share_of_list_price / 1_000_000 for kind, price in per_million.items()}

    async def ask[Shape: BaseModel](self, messages: list[dict[str, str]], shape: type[Shape], *, purpose: str, least_tokens: int,
                                    most_tokens: int = 16_000, keep_usd: float = 0.0) -> Shape:
        problem = ""
        async with httpx2.AsyncClient(timeout=self.seconds) as http:
            for attempt in range(self.tries):
                if attempt:
                    await asyncio.sleep(self.pause_s * 2 ** (attempt - 1))
                text, problem = await self._call(http, messages, shape, purpose, (least_tokens, most_tokens), keep_usd)
                if problem:
                    continue
                try:
                    return shape.model_validate_json(text)
                except ValidationError as e:
                    problem = f"the reply did not fit {shape.__name__}: {'; '.join(x['msg'] for x in e.errors()[:3])}"
                    self.purse.calls[-1]["problem"] = problem
                    messages = [*messages, {"role": "assistant", "content": text or "(empty)"},
                                {"role": "user", "content": f"That could not be read: {problem}. Send the whole reply again, as JSON."}]
        raise ModelFailed(f"{self.offer.model} failed {self.tries} times: {problem}")

    async def _call(self, http: httpx2.AsyncClient, messages: list[dict[str, str]], shape: type[BaseModel], purpose: str, tokens: tuple[int, int],
                    keep_usd: float) -> tuple[str, str]:
        body: dict[str, Any] = {"model": self.offer.model, "messages": messages, "reasoning": {"effort": self.effort}, "usage": {"include": True},
                "response_format": {"type": "json_schema", "json_schema": {"name": shape.__name__, "strict": True,
                                                                           "schema": shape.model_json_schema()}}}
        if self.offer.providers:
            body["provider"] = {"only": [*self.offer.providers], "allow_fallbacks": len(self.offer.providers) > 1}
        prompt_usd = len(json.dumps(body)) / CHARS_PER_TOKEN_AT_LEAST * self._usd["input"]
        left_usd = self.purse.limit_usd - self.purse.spent_usd - keep_usd
        least, most = tokens
        body["max_tokens"] = min(most, int((left_usd - prompt_usd) / self._usd["output"])) if self._usd["output"] else most
        if left_usd <= 0 or body["max_tokens"] < least:
            raise OutOfMoney(f"${left_usd:.4f} is too little for {purpose}")
        call: dict[str, Any] = {"purpose": purpose, "model": self.offer.model, "status": "no answer", "most_tokens": body["max_tokens"],
                                "usd": round(prompt_usd + body["max_tokens"] * self._usd["output"], 6)}
        self.purse.calls.append(call)
        started = time.monotonic()
        try:
            answer = await http.post(f"{self.upstream.url}/chat/completions", json=body,
                                     headers={"Authorization": f"Bearer {self.upstream.key}"})
            call["status"] = answer.status_code
            reply = answer.json() if answer.status_code == 200 else {}
            if error := reply.get("error"):
                call["status"] = error.get("code") or "error"
        except (httpx2.HTTPError, ValueError) as e:
            call["status"] = type(e).__name__
            return "", f"no answer: {type(e).__name__}"
        finally:
            call["seconds"] = round(time.monotonic() - started, 1)
        if call["status"] != 200:
            call["usd"] = 0.0
            if call["status"] in (400, 401, 402, 403, 404):
                raise ModelFailed(f"{self.offer.model} refused {purpose}: {call['status']} {answer.text[:200]}")
            return "", f"the service answered {call['status']}"
        usage, choice = reply["usage"], reply["choices"][0]
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        call.update({"provider": reply.get("provider"), "prompt": usage["prompt_tokens"], "cached": cached, "output": usage["completion_tokens"],
                 "thinking": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"), "finish": choice.get("finish_reason")})
        worked_out = (usage["prompt_tokens"] - cached) * self._usd["input"] + cached * self._usd["cacheRead"] + usage["completion_tokens"] * self._usd["output"]
        call["usd"] = round(usage["cost"] if usage.get("cost") is not None else worked_out, 6)
        if choice.get("finish_reason") == "length":
            call["problem"] = f"cut off at {body['max_tokens']} tokens"
            if body["max_tokens"] < most:
                raise OutOfMoney(f"{purpose} was {call['problem']}, all that the money allowed")
            return "", f"the reply was {call['problem']}"
        return choice["message"].get("content") or "", ""
