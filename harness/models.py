import asyncio
import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2
from pydantic import BaseModel, ValidationError

CHARS_PER_TOKEN_AT_LEAST = 2.5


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
EVERY_MODEL = (GLM_FREE, GLM, NEON_NOT_URGENT, NEON)
OPUS_MODEL = "claude-opus-5-5"
OPUS_USD_PER_MILLION: dict[str, float] = {"input": 4.0, "output": 20.0, "cacheRead": 0.20, "cacheWrite": 5.0}


async def offered_by(upstream: Upstream) -> frozenset[str]:
    """The models that a service lists. Nothing when it has no list."""
    try:
        async with httpx2.AsyncClient(timeout=20) as http:
            answer = await http.get(f"{upstream.url.rstrip('/')}/models", headers={"Authorization": f"Bearer {upstream.key}"})
            return frozenset(m["id"] for m in answer.json()["data"]) if answer.status_code == 200 else frozenset()
    except (httpx2.HTTPError, ValueError, KeyError, TypeError):
        return frozenset()


def still_there[Wanted: (str, Offer)](wanted: tuple[Wanted, ...], offered: frozenset[str]) -> tuple[Wanted, ...]:
    """Those that the service offers, in our order. All of them when none is listed, so that the first call says what is wrong."""
    return tuple(w for w in wanted if (w.model if isinstance(w, Offer) else w.partition("@")[0]) in offered) or wanted


class ModelFailed(Exception):
    pass


class OutOfMoney(Exception):
    pass


class CutOff(OutOfMoney):
    """The money ended in the middle of a reply. `said` is what came before that."""

    def __init__(self, message: str, said: str):
        super().__init__(message)
        self.said = said


@dataclass
class Purse:
    limit_usd: float
    calls: list[dict[str, Any]] = field(default_factory=list)
    tell: Callable[[float], None] = lambda usd: None

    def reports_to(self, tell: Callable[[float], None]) -> None:
        self.tell = tell
        tell(self.spent_usd)

    def begin(self, call: dict[str, Any]) -> None:
        """Its price is the highest it can have, until the answer says what it was."""
        self.calls.append(call)
        self.tell(self.spent_usd)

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
        self.purse.begin(call)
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
            call["cut_off"] = choice["message"].get("content") or ""
            if body["max_tokens"] < most:
                raise CutOff(f"{purpose} was {call['problem']}, all that the money allowed", call["cut_off"])
            return "", f"the reply was {call['problem']}"
        return choice["message"].get("content") or "", ""


class FirstThatAnswers:
    """Offers from the cheapest up. One that failed is not asked again."""

    def __init__(self, offers: tuple[Offer, ...], upstream: Upstream, prices: Path, purse: Purse, *, effort: str, pause_s: float):
        self.models = [MeteredModel(upstream, offer, prices, purse, effort=effort, pause_s=pause_s, tries=3 if offer == offers[-1] else 2)
                       for offer in offers]

    async def ask[Shape: BaseModel](self, messages: list[dict[str, str]], shape: type[Shape], **options: Any) -> Shape:
        while True:
            try:
                return await self.models[0].ask(messages, shape, **options)
            except ModelFailed:
                if len(self.models) == 1:
                    raise
                self.models.pop(0)


class MeteredAnthropic:
    def __init__(self, upstream: Upstream, purse: Purse, *, model: str = OPUS_MODEL,
                 usd_per_million: dict[str, float] | None = None, effort: str = "low",
                 seconds: float = 240.0, tries: int = 3, pause_s: float = 2.0):
        self.upstream = upstream
        self.model = model
        self.purse = purse
        self.effort = effort
        self.seconds = seconds
        self.tries = tries
        self.pause_s = pause_s
        rates = usd_per_million or OPUS_USD_PER_MILLION
        self._usd = {kind: price / 1_000_000 for kind, price in rates.items()}

    async def ask[Shape: BaseModel](self, system: str, user: str, shape: type[Shape], *, purpose: str,
                                    least_tokens: int, most_tokens: int = 12_000, keep_usd: float = 0.0, then: str = "") -> Shape:
        """`user` is kept in the provider's cache, so asking again with the same `user` and something new in `then` is cheap."""
        # With a line break at its end, the cached text is not found again once `then` follows it.
        cached = {"type": "text", "text": user.rstrip(), "cache_control": {"type": "ephemeral"}}
        content = [cached, *([{"type": "text", "text": then}] if then else [])]
        messages: list[dict[str, Any]] = [{"role": "user", "content": content}]
        problem = ""
        async with httpx2.AsyncClient(timeout=self.seconds) as http:
            for attempt in range(self.tries):
                if attempt:
                    await asyncio.sleep(self.pause_s * 2 ** (attempt - 1))
                data, problem = await self._call(http, system, messages, shape, purpose, (least_tokens, most_tokens), keep_usd)
                if problem:
                    continue
                try:
                    return shape.model_validate(data)
                except ValidationError as e:
                    problem = f"the reply did not fit {shape.__name__}: {'; '.join(x['msg'] for x in e.errors()[:3])}"
                    self.purse.calls[-1]["problem"] = problem
                    messages = [
                        *messages,
                        {"role": "assistant", "content": json.dumps(data, ensure_ascii=False)[:2000]},
                        {"role": "user", "content": f"That could not be read: {problem}. Call {shape.__name__} again with valid input."},
                    ]
        raise ModelFailed(f"{self.model} failed {self.tries} times: {problem}")

    async def _call(self, http: httpx2.AsyncClient, system: str, messages: list[dict[str, Any]], shape: type[BaseModel],
                    purpose: str, tokens: tuple[int, int], keep_usd: float) -> tuple[Any, str]:
        schema_note = (
            f"\n\nReturn ONLY one valid JSON object matching this JSON Schema for {shape.__name__} "
            f"(no prose, no markdown fences):\n{json.dumps(shape.model_json_schema(), ensure_ascii=False)}"
        )
        body: dict[str, Any] = {
            "model": self.model,
            "system": system + schema_note,
            "messages": messages,
        }
        if self.effort:
            body["output_config"] = {"effort": self.effort}
        prefix = body["system"] + messages[0]["content"][0]["text"]
        is_cached = any(c.get("prefix") == hash(prefix) and c.get("in_cache") for c in self.purse.calls)
        fresh = len(json.dumps(body)) - len(json.dumps(prefix))
        prompt_usd = (fresh * self._usd["input"] + len(json.dumps(prefix)) * self._usd["cacheRead" if is_cached else "cacheWrite"]) / CHARS_PER_TOKEN_AT_LEAST
        left_usd = self.purse.limit_usd - self.purse.spent_usd - keep_usd
        least, most = tokens
        body["max_tokens"] = min(most, int((left_usd - prompt_usd) / self._usd["output"])) if self._usd["output"] else most
        if left_usd <= 0 or body["max_tokens"] < least:
            raise OutOfMoney(f"${left_usd:.4f} is too little for {purpose}")
        call: dict[str, Any] = {
            "prefix": hash(prefix),
            "purpose": purpose, "model": self.model, "status": "no answer", "most_tokens": body["max_tokens"],
            "usd": round(prompt_usd + body["max_tokens"] * self._usd["output"], 6),
        }
        self.purse.begin(call)
        started = time.monotonic()
        try:
            answer = await http.post(
                f"{self.upstream.url.rstrip('/')}/v1/messages",
                json=body,
                headers={"x-api-key": self.upstream.key, "anthropic-version": "2023-06-01"},
            )
            call["status"] = answer.status_code
            reply = answer.json() if answer.status_code == 200 else {}
        except (httpx2.HTTPError, ValueError) as e:
            call["status"] = type(e).__name__
            return None, f"no answer: {type(e).__name__}"
        finally:
            call["seconds"] = round(time.monotonic() - started, 1)
        if call["status"] != 200:
            call["usd"] = 0.0
            if call["status"] in (400, 401, 402, 403, 404):
                raise ModelFailed(f"{self.model} refused {purpose}: {call['status']} {answer.text[:200]}")
            return None, f"the service answered {call['status']}"
        usage = reply.get("usage") or {}
        inp = int(usage.get("input_tokens") or 0)
        cached = int(usage.get("cache_read_input_tokens") or 0)
        created = int(usage.get("cache_creation_input_tokens") or 0)
        out = int(usage.get("output_tokens") or 0)
        worked_out = (inp * self._usd["input"] + cached * self._usd["cacheRead"]
                      + created * self._usd["cacheWrite"] + out * self._usd["output"])
        call.update({"prompt": inp + cached + created, "cached": cached, "in_cache": bool(cached or created), "output": out,
                     "finish": reply.get("stop_reason"), "usd": round(worked_out, 6)})
        blocks = reply.get("content") or []
        if reply.get("stop_reason") == "max_tokens":
            call["problem"] = f"cut off at {body['max_tokens']} tokens"
            call["cut_off"] = "".join(b.get("text") or "" for b in blocks if b.get("type") == "text")
            if body["max_tokens"] < most:
                raise CutOff(f"{purpose} was {call['problem']}, all that the money allowed", call["cut_off"])
            return None, f"the reply was {call['problem']}"
        if tool_block := next((b for b in blocks if b.get("type") == "tool_use"), None):
            return tool_block.get("input"), ""
        raw_text = "\n".join(str(b.get("text") or "") for b in blocks if b.get("type") == "text").strip()
        if raw_text.startswith("```"):
            lines = raw_text.splitlines()
            raw_text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:]).strip()
        try:
            return json.loads(raw_text), ""
        except ValueError as e:
            return None, f"reply was not valid JSON: {e}"
