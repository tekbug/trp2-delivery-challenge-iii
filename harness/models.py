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
    usd_per_million: dict[str, float] | None = field(default=None, hash=False)


@dataclass(frozen=True)
class ModelEntry:
    id: str
    input_usd: float
    output_usd: float
    cache_read_usd: float
    cache_write_usd: float
    context_window: int = 128_000

    def as_usd_dict(self) -> dict[str, float]:
        return {"input": self.input_usd, "output": self.output_usd, "cacheRead": self.cache_read_usd, "cacheWrite": self.cache_write_usd}


DEFAULT_USD_PER_MILLION: dict[str, float] = {"input": 1.0, "output": 4.0, "cacheRead": 0.25, "cacheWrite": 1.0}
NON_CHAT_TOKENS = ("embed", "whisper", "tts", "dall-e", "image", "audio", "moderation", "rerank", "transcribe")

GLM_FREE = Offer("z-ai/glm-5.3:free")
GLM = Offer("z-ai/glm-5.3", ("z-ai",))
NEON = Offer("google/gemini-4-neon", ("google-ai-studio", "google-vertex/global"))
NEON_NOT_URGENT = Offer("google/gemini-4-neon", ("google-ai-studio/flex",), 0.5)
EVERY_MODEL = (GLM_FREE, GLM, NEON_NOT_URGENT, NEON)
OPUS_MODEL = "claude-opus-5-5"
OPUS_USD_PER_MILLION: dict[str, float] = {"input": 4.0, "output": 20.0, "cacheRead": 0.20, "cacheWrite": 5.0}


def _per_million(raw: Any, default: float) -> float:
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return default
    if value < 0:
        return default
    # OpenRouter reports per-token USD (e.g. "0.0000005"); convert to per-million USD.
    return round(value * 1_000_000, 6) if value < 0.01 else round(value, 6)


async def catalog_from(upstream: Upstream) -> dict[str, ModelEntry]:
    """Read available model IDs and pricing (when reported) from an OpenAI-compatible `/models` endpoint."""
    try:
        async with httpx2.AsyncClient(timeout=20) as http:
            answer = await http.get(f"{upstream.url.rstrip('/')}/models", headers={"Authorization": f"Bearer {upstream.key}"})
            if answer.status_code != 200:
                return {}
            items = answer.json().get("data") or []
    except (httpx2.HTTPError, ValueError, KeyError, TypeError):
        return {}
    catalog: dict[str, ModelEntry] = {}
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            continue
        mid = item["id"]
        pricing = item.get("pricing") if isinstance(item.get("pricing"), dict) else {}
        inp = _per_million(pricing.get("prompt"), DEFAULT_USD_PER_MILLION["input"])
        out = _per_million(pricing.get("completion"), DEFAULT_USD_PER_MILLION["output"])
        cache_r = _per_million(pricing.get("input_cache_read"), round(inp * 0.25, 6))
        cache_w = _per_million(pricing.get("input_cache_write"), inp)
        ctx = int(item.get("context_length") or item.get("context_window") or 128_000)
        catalog[mid] = ModelEntry(mid, inp, out, cache_r, cache_w, ctx)
    return catalog


async def offered_by(upstream: Upstream) -> frozenset[str]:
    """The models that a service lists. Nothing when it has no list."""
    return frozenset(await catalog_from(upstream))


def still_there[Wanted: (str, Offer)](wanted: tuple[Wanted, ...], offered: frozenset[str]) -> tuple[Wanted, ...]:
    """Those that the service offers, in our order. All of them when none is listed, so that the first call says what is wrong."""
    return tuple(w for w in wanted if (w.model if isinstance(w, Offer) else w.partition("@")[0]) in offered) or wanted


def _is_chat_model(model_id: str) -> bool:
    low = model_id.lower()
    return not any(tok in low for tok in NON_CHAT_TOKENS)


def _bare_name(model_id: str) -> str:
    return model_id.strip().lower().split("/")[-1].split(":")[0].replace(".", "-").replace("_", "-")


@dataclass(frozen=True)
class ResolvedPool:
    """Resolved client-agnostic and model-agnostic roles for a run, guaranteed disjoint between builders and judge."""

    askers: tuple[Offer, ...]
    writers: tuple[Offer, ...]
    practice: tuple[Offer, ...]
    build_models: tuple[str, ...]
    live_models: tuple[str, ...]
    judge_model: str
    judge_backend: str  # "anthropic" | "openai"
    judge_usd: dict[str, float] | None = None
    prices: dict[str, dict[str, float]] = field(default_factory=dict)


def resolve_pool(
    *,
    catalog: dict[str, ModelEntry],
    default_askers: tuple[Offer, ...],
    default_writers: tuple[Offer, ...],
    default_build: tuple[str, ...],
    default_live: tuple[str, ...],
    env: dict[str, str] | None = None,
    has_anthropic: bool = False,
) -> ResolvedPool:
    """Pick reader, builder, live, and disjoint judge models from explicit env overrides, known defaults, or whatever `/models` offers."""
    env = env or {}
    offered = frozenset(catalog)
    prices = {mid: entry.as_usd_dict() for mid, entry in catalog.items()}

    def _offer(mid: str) -> Offer:
        return Offer(mid, usd_per_million=prices.get(mid))

    def _split(name: str) -> list[str]:
        return [m.strip() for m in env.get(name, "").split(",") if m.strip()]

    reader_env = _split("HARNESS_READER_MODEL")
    builder_env = _split("HARNESS_BUILDER_MODEL")
    judge_env = env.get("HARNESS_JUDGE_MODEL", "").strip()
    live_env = _split("HARNESS_LIVE_MODEL")

    # 1. Explicit env overrides win cleanly (lets the user point at any cheap or custom model immediately)
    if reader_env or builder_env or live_env:
        writers_ids = builder_env or reader_env
        readers_ids = reader_env or writers_ids
        live_ids = live_env or readers_ids
        # Avoid paid-reader cache thrashing unless the reader is free or <= 50% of writer input price
        writer_in = (prices.get(writers_ids[-1]) or DEFAULT_USD_PER_MILLION)["input"]
        cheap_readers = [r for r in readers_ids if r != writers_ids[-1] and (prices.get(r) or DEFAULT_USD_PER_MILLION)["input"] <= writer_in * 0.5]
        build_models = tuple(dict.fromkeys([*cheap_readers, *writers_ids]))
        askers = tuple(_offer(m) for m in dict.fromkeys([*readers_ids, *writers_ids]))
        writers = tuple(_offer(m) for m in writers_ids)
        practice = askers
        live_models = tuple(dict.fromkeys(live_ids))
    elif offered and not any(m in offered for m in default_build):
        # 2. Automatic model-agnostic fallback: the service offers an unfamiliar catalog (sandbox or cheap provider)
        chat = [e for e in catalog.values() if _is_chat_model(e.id)]
        chat.sort(key=lambda e: (e.input_usd + e.output_usd, e.id))
        if chat:
            cheapest = chat[0]
            strongest = chat[-1]
            # Only put a 2nd reader tier ahead of the writer when it is genuinely cheaper (<= 50% input price)
            build_list = [cheapest.id, strongest.id] if cheapest.id != strongest.id and cheapest.input_usd <= strongest.input_usd * 0.5 else [strongest.id]
            build_models = tuple(dict.fromkeys(build_list))
            askers = tuple(_offer(m) for m in dict.fromkeys([cheapest.id, strongest.id]))
            writers = (_offer(strongest.id),)
            practice = askers
            live_models = tuple(dict.fromkeys([cheapest.id, strongest.id]))
        else:
            askers, writers, practice = default_askers, default_writers, EVERY_MODEL
            build_models, live_models = default_build, default_live
    else:
        # 3. Default pool filtered to what the service offers
        askers = still_there(default_askers, offered)
        writers = still_there(default_writers, offered)
        practice = still_there(EVERY_MODEL, offered)
        build_models = still_there(default_build, offered)
        live_models = still_there(default_live, offered)

    # 4. Judge selection: explicit env -> Anthropic Opus (if key present & not overridden to OpenAI) -> disjoint strongest catalog model
    builder_bares = {_bare_name(m) for m in build_models}
    if judge_env:
        is_anthropic = has_anthropic and judge_env.startswith("claude-") and "/" not in judge_env
        judge_backend = "anthropic" if is_anthropic else "openai"
        judge_model = judge_env
        judge_usd = None if is_anthropic else prices.get(judge_env)
    elif has_anthropic and _bare_name(OPUS_MODEL) not in builder_bares:
        judge_backend, judge_model, judge_usd = "anthropic", OPUS_MODEL, None
    else:
        disjoint = [e for e in catalog.values() if _is_chat_model(e.id) and _bare_name(e.id) not in builder_bares]
        disjoint.sort(key=lambda e: (e.input_usd + e.output_usd, e.id))
        if disjoint:
            pick = disjoint[-1]
            judge_backend, judge_model, judge_usd = "openai", pick.id, pick.as_usd_dict()
        else:
            judge_backend, judge_model, judge_usd = ("anthropic", OPUS_MODEL, None) if has_anthropic else ("none", "", None)

    return ResolvedPool(askers, writers, practice, build_models, live_models, judge_model, judge_backend, judge_usd, prices)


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


def _extract_json_text(raw: str) -> str:
    text = (raw or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1] if len(lines) > 1 and lines[-1].strip() == "```" else lines[1:]).strip()
    return text


def _load_per_million(prices: Path | None, offer: Offer) -> dict[str, float]:
    if offer.usd_per_million:
        return offer.usd_per_million
    if prices and prices.exists():
        models = json.loads(prices.read_text()).get("models") or {}
        for key in (f"openrouter/{offer.model}", offer.model):
            if key in models and isinstance(models[key].get("usd"), dict):
                return models[key]["usd"]
    return DEFAULT_USD_PER_MILLION


class MeteredModel:
    def __init__(self, upstream: Upstream, offer: Offer, prices: Path | None, purse: Purse, *, effort: str = "low", seconds: float = 240,
                 tries: int = 3, pause_s: float = 2.0):
        self.upstream = upstream
        self.offer = offer
        self.purse = purse
        self.effort = effort
        self.seconds = seconds
        self.tries = tries
        self.pause_s = pause_s
        self._plain_json = False
        per_million = _load_per_million(prices, offer)
        self._usd = {kind: price * offer.share_of_list_price / 1_000_000 for kind, price in per_million.items()}

    async def ask_cached[Shape: BaseModel](self, system: str, user: str, shape: type[Shape], *, purpose: str,
                                           least_tokens: int, most_tokens: int = 12_000, keep_usd: float = 0.0, then: str = "") -> Shape:
        """Drop-in equivalent of `MeteredAnthropic.ask` so `Examiner` can run on any disjoint OpenAI-compatible model."""
        prompt = f"{user.rstrip()}\n\n{then}" if then else user.rstrip()
        messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
        return await self.ask(messages, shape, purpose=purpose, least_tokens=least_tokens, most_tokens=most_tokens, keep_usd=keep_usd)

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
                    return shape.model_validate_json(_extract_json_text(text))
                except ValidationError as e:
                    problem = f"the reply did not fit {shape.__name__}: {'; '.join(x['msg'] for x in e.errors()[:3])}"
                    self.purse.calls[-1]["problem"] = problem
                    messages = [*messages, {"role": "assistant", "content": text or "(empty)"},
                                {"role": "user", "content": f"That could not be read: {problem}. Send the whole reply again, as JSON."}]
        raise ModelFailed(f"{self.offer.model} failed {self.tries} times: {problem}")

    async def _call(self, http: httpx2.AsyncClient, messages: list[dict[str, str]], shape: type[BaseModel], purpose: str, tokens: tuple[int, int],
                    keep_usd: float) -> tuple[str, str]:
        is_openrouter = "openrouter.ai" in self.upstream.url.lower()
        send_messages = list(messages)
        if self._plain_json:
            schema_note = (
                f"\n\nReturn ONLY one valid JSON object matching this JSON Schema for {shape.__name__} "
                f"(no prose, no markdown fences):\n{json.dumps(shape.model_json_schema(), ensure_ascii=False)}"
            )
            if send_messages and send_messages[0].get("role") == "system":
                send_messages[0] = {**send_messages[0], "content": send_messages[0]["content"] + schema_note}
            else:
                send_messages = [{"role": "system", "content": schema_note.strip()}, *send_messages]
            body: dict[str, Any] = {"model": self.offer.model, "messages": send_messages}
        else:
            body = {
                "model": self.offer.model,
                "messages": send_messages,
                "response_format": {"type": "json_schema", "json_schema": {"name": shape.__name__, "strict": True, "schema": shape.model_json_schema()}},
            }
            if self.effort:
                body["reasoning"] = {"effort": self.effort}
            if is_openrouter or self.offer.providers:
                body["usage"] = {"include": True}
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
            answer = await http.post(f"{self.upstream.url.rstrip('/')}/chat/completions", json=body,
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
            # Many cheap OpenAI-compatible endpoints reject `reasoning` or `strict` `json_schema` with HTTP 400:
            # degrade once to schema-in-prompt plain JSON mode so any model can work cleanly.
            if call["status"] == 400 and not self._plain_json:
                self._plain_json = True
                return "", "retrying in plain-JSON schema mode after HTTP 400"
            if call["status"] in (400, 401, 402, 403, 404):
                raise ModelFailed(f"{self.offer.model} refused {purpose}: {call['status']} {answer.text[:200]}")
            return "", f"the service answered {call['status']}"
        usage, choice = reply.get("usage") or {}, reply["choices"][0]
        prompt_toks = int(usage.get("prompt_tokens") or 0)
        out_toks = int(usage.get("completion_tokens") or 0)
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        call.update({"provider": reply.get("provider"), "prompt": prompt_toks, "cached": cached, "output": out_toks,
                 "thinking": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"), "finish": choice.get("finish_reason")})
        worked_out = (prompt_toks - cached) * self._usd["input"] + cached * self._usd["cacheRead"] + out_toks * self._usd["output"]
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
