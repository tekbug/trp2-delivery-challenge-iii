"""Uses the client's practice copy, where nothing is real, to see what their services answer. The list of tools says what goes
in and never what comes out, and an app built on a guess fails on its first real request."""

import asyncio
import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

from .models import GLM, GLM_FREE, NEON, NEON_NOT_URGENT, FirstThatAnswers, ModelFailed, Offer, OutOfMoney, Purse, Upstream
from .mold import Conversation, Mold
from .orders import OrderRun, without_secrets
from .world import WorldClient, WorldError, entering

KEY = "idempotency_key"
PAGE_CHARACTERS = 200
SHOWN_CHARACTERS = 1500
SAMPLES_OF_EACH = 3
NEIGHBOURS = 12
FIRST_RECORDS = ("PT-1", "PO-1")
UNAVAILABLE = re.compile(r"\b50[234]\b|unavailable|timed? ?out", re.IGNORECASE)
MENTIONS_A_NAME = re.compile(r"\b(practice|sample|example)\b|#\w|\b(?=\w*[A-Za-z])(?=\w*\d)[\w-]{2,}\b|\b[A-Z]{2,}-\d+", re.IGNORECASE)

TRIER = f"""You try out a client's services on their practice copy. Nothing there is real, and all of it is put back afterwards. An app will \
be built from what you find: its builder knows what each service takes, and only your calls show what it answers.

- Get one successful answer from every tool in the list. Read first: the answers give you the ids, names and amounts that other calls need.
- Use only ids and names that you can see in what the client said or in an earlier answer. Never make one up, except to see a refusal.
- Read a few different records, so that the fields that are only sometimes filled show up.
- Then get the refusals the app will meet: an unknown id, an amount above what is left, something that cannot be done.
- When a call was refused, its error says what to change.
- `args_json` is the call's input as a JSON object. `{KEY}` is added for you.

Send up to 12 calls at a time. Set `enough` to true, with no calls, when there is nothing more to learn."""


class Sample(BaseModel):
    tool: str
    args: dict[str, Any]
    output: Any = None
    error: str = ""


class Try(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool: str
    args_json: str


class Tries(BaseModel):
    model_config = ConfigDict(extra="forbid")

    calls: list[Try]
    enough: bool


class Practice:
    def __init__(self, *, upstream: Upstream, prices: Path, keep: Path, stop_file: Path,
                 models: tuple[Offer, ...] = (GLM_FREE, GLM, NEON_NOT_URGENT, NEON), most_usd: float = 0.04, rounds: int = 5,
                 seconds: float = 600, pause_s: float = 2.0):
        self.upstream = upstream
        self.prices = prices
        self.keep = keep
        self.stop_file = stop_file
        self.models = models
        self.most_usd = most_usd
        self.rounds = rounds
        self.seconds = seconds
        self.pause_s = pause_s

    async def run(self, run: OrderRun, *, mold: Mold, services: list[dict[str, Any]]) -> list[Sample]:
        kept = self.keep / run.order.product_id / run.order.order_id.replace("/", "_") / "samples.json"
        if kept.exists():
            return TypeAdapter(list[Sample]).validate_json(kept.read_text())
        run.at("discovering", "practice", "Trying the client's services on their practice copy.")
        purse, samples, ended = Purse(self.most_usd), [], ""
        with run.stage("practice", harness="direct", model=self.models[-1].model, most_usd=self.most_usd) as work:
            try:
                async with asyncio.timeout(self.seconds), entering(run.order.world.mcp_url, run.order.world.factory_token) as world:
                    await world.call("practice_reset")
                    try:
                        samples += await read_what_needs_no_id(world, services)
                        samples += await read_the_first_records(world, services)
                        samples += await read_the_neighbours(world, services, samples)
                        await self._try_the_rest(world, run, mold, services, samples, purse)
                        samples += await read_the_neighbours(world, services, samples)
                    finally:
                        await world.call("practice_reset")
            except (TimeoutError, OutOfMoney, ModelFailed, WorldError) as e:
                ended = f" It ended early: {str(e) or type(e).__name__}."
            finally:
                work.cost_usd, work.tokens_in, work.tokens_out = purse.spent_usd, purse.tokens("prompt"), purse.tokens("output")
            missing = never_answered(services, samples)
            work.note = (f"{len(samples)} calls, {len(services) - len(missing)} of {len(services)} services answered."
                         f"{f' Never seen: {', '.join(missing)}.' if missing else ''}{ended}")
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(without_secrets(as_json(samples), run.order))
        return samples

    async def _try_the_rest(self, world: WorldClient, run: OrderRun, mold: Mold, services: list[dict[str, Any]], samples: list[Sample],
                            purse: Purse) -> None:
        models = FirstThatAnswers(self.models, self.upstream, self.prices, purse, effort="low", pause_s=self.pause_s)
        talk = Conversation(run.order.client_name, run.order.request_text, {}, run.answers())
        said = [s.words for s in talk.said().values() if MENTIONS_A_NAME.search(s.words)]
        known = {s["name"]: s for s in services}
        setting = "\n".join(["The services:", *(json.dumps(s) for s in what_goes_in(services)), "",
                             "What the app is for:", mold.purpose, "", "What the client said that names something:", *dict.fromkeys(said)])
        for _ in range(self.rounds):
            if self.stop_file.exists():
                raise ModelFailed("stopped by a person")
            missing = never_answered(services, samples)
            turn = "\n".join(["Your calls so far:", *(_shown(s) for s in samples), "",
                              f"No successful answer yet from: {', '.join(missing)}." if missing else "Every tool has answered once."])
            wanted = await models.ask([{"role": "system", "content": TRIER}, {"role": "user", "content": f"{setting}\n\n{turn}"}], Tries,
                                      purpose="trying the services", least_tokens=800, most_tokens=4000)
            new = [c for c in map(_readable, wanted.calls) if c and c[0] in known and not any((s.tool, s.args) == c for s in samples)]
            if not new:
                return
            for tool, args in new[:12]:
                samples.append(await _call(world, known[tool], args, number=len(samples)))
                if (other := without_marks(samples[-1])) and not any((s.tool, s.args) == (tool, other) for s in samples):
                    samples.append(await _call(world, known[tool], other, number=len(samples)))


async def read_what_needs_no_id(world: WorldClient, services: list[dict[str, Any]]) -> list[Sample]:
    """Lists first, then everything the lists name, such as each page of a handbook. No model is asked."""
    reads = {s["name"]: s for s in services if KEY not in _inputs(s)}
    samples = [await _call(world, s, {}) for s in reads.values() if not _needed(s)]
    for tool, service in reads.items():
        if len(_needed(service)) != 1:
            continue
        name, family = _needed(service)[0], tool.split("_")[0]
        lists = [s.output for s in samples if not s.error and not s.args and s.tool.split("_")[0] == family]
        for value in list(dict.fromkeys(_named(lists, (name, "id", "slug", "name"))))[:12]:
            samples.append(await _call(world, service, {name: value}))
    return samples


async def read_the_first_records(world: WorldClient, services: list[dict[str, Any]]) -> list[Sample]:
    """Sim Hours numbers the records of a practice copy this way, and neither the client nor the list of tools says so."""
    asked = [(s, _needed(s)[0], value) for s in services if KEY not in _inputs(s) and len(_needed(s)) == 1 for value in FIRST_RECORDS]
    return [sample for s, name, value in asked if name.endswith("_id") and not (sample := await _call(world, s, {name: value})).error]


async def read_the_neighbours(world: WorldClient, services: list[dict[str, Any]], samples: list[Sample]) -> list[Sample]:
    """A field that is empty in every answer hides what it looks like when filled. Ids often count up, so the records beside the known
    ones are read until one shows it. No model is asked."""
    found = []
    for service in services:
        if KEY in _inputs(service) or len(_needed(service)) != 1:
            continue
        name = _needed(service)[0]
        mine = [s for s in samples if s.tool == service["name"] and not s.error and set(s.args) == {name}]
        for value in _neighbours([str(s.args[name]) for s in mine])[:NEIGHBOURS]:
            if not (hidden := _always_empty(mine)):
                break
            sample = await _call(world, service, {name: value})
            if not sample.error and hidden - _always_empty([*mine, sample]):
                mine.append(sample)
                found.append(sample)
    return found


def without_marks(refused: Sample) -> dict[str, Any] | None:
    """People write #sales and @ana. Many services know them as sales and ana, and refuse the mark without saying so."""
    marked = [k for k, v in refused.args.items() if isinstance(v, str) and re.match(r"[#@]\w", v) and v in refused.error]
    return refused.args | {k: refused.args[k][1:] for k in marked} if marked else None


def other_spellings(samples: list[Sample]) -> dict[tuple[str, str, str], str]:
    """What a service refused with a mark and took without it: (tool, input, refused) -> taken."""
    taken = {(s.tool, k, v) for s in samples if not s.error for k, v in s.args.items() if isinstance(v, str)}
    return {(s.tool, k, s.args[k]): v for s in samples if s.error for k, v in (without_marks(s) or {}).items()
            if v != s.args[k] and (s.tool, k, v) in taken}


def what_goes_in(services: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{k: s[k] for k in ("name", "description", "inputSchema") if k in s} for s in services]


def page_text(sample: Sample) -> str:
    longest = max(_texts(sample.output), key=len, default="")
    return longest if len(longest) >= PAGE_CHARACTERS else ""


def never_answered(services: list[dict[str, Any]], samples: list[Sample]) -> list[str]:
    answered = {s.tool for s in samples if not s.error}
    return [s["name"] for s in services if s["name"] not in answered]


def chosen(samples: list[Sample]) -> list[Sample]:
    """For each tool the answers that differ most in shape, and each kind of refusal once."""
    picked: list[Sample] = []
    for tool in dict.fromkeys(s.tool for s in samples):
        mine, shapes, refusals = [s for s in samples if s.tool == tool], [], set()
        for s in mine:
            if s.error and (kind := " ".join(re.findall(r"[A-Za-z_]{3,}", s.error))[:60]) not in refusals:
                refusals.add(kind)
                picked.append(s)
            elif not s.error and (shape := _filled(s.output)) not in shapes:
                shown = [p for p in picked if p.tool == tool and not p.error]
                if len(shapes) < SAMPLES_OF_EACH or _always_empty(shown) - _always_empty([*shown, s]):
                    shapes.append(shape)
                    picked.append(s)
    return picked


def as_json(samples: list[Sample]) -> str:
    rows = [s.model_dump(include={"tool", "args", "error" if s.error else "output"}) for s in samples]
    return "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n"


def fields_never_seen(tool: str, answer: Any, samples: list[Sample]) -> list[str]:
    """The fields of a made-up answer that the real service never returned."""
    real = [s.output for s in samples if s.tool == tool and not s.error]
    if not real:
        return []
    seen, empty = set(), set()
    for output in real:
        for path, value in _fields(output):
            (empty if value in (None, [], {}) else seen).add(path)
    return [path for path, _ in _fields(answer) if path not in seen | empty and not any(path.startswith((f"{e}.", f"{e}[")) for e in empty)]


async def _call(world: WorldClient, service: dict[str, Any], args: dict[str, Any], number: int = 0) -> Sample:
    keyed = {KEY: f"practice-{number}"} if KEY in _inputs(service) else {}
    for attempt in range(4):
        try:
            return Sample(tool=service["name"], args=args, output=await world.call(service["name"], **(args | keyed)))
        except WorldError as e:
            error = str(e)
            if not UNAVAILABLE.search(error):
                break
            await asyncio.sleep(0.2 * 2**attempt)
    return Sample(tool=service["name"], args=args, error=error)


def _readable(call: Try) -> tuple[str, dict[str, Any]] | None:
    try:
        args = TypeAdapter(dict[str, Any]).validate_json(call.args_json or "{}")
    except ValidationError:
        return None
    return call.tool, {k: v for k, v in args.items() if k != KEY}


def _shown(s: Sample) -> str:
    answer = f"refused: {s.error}" if s.error else json.dumps(s.output, ensure_ascii=False)
    return f"{s.tool} {json.dumps(s.args, ensure_ascii=False)} -> {answer[:SHOWN_CHARACTERS]}"


def _inputs(service: dict[str, Any]) -> dict[str, Any]:
    return (service.get("inputSchema") or {}).get("properties") or {}


def _needed(service: dict[str, Any]) -> list[str]:
    return list((service.get("inputSchema") or {}).get("required") or [])


def _named(value: Any, names: tuple[str, ...]) -> list[str]:
    if isinstance(value, dict):
        mine = next(([value[n]] for n in names if isinstance(value.get(n), str)), [])
        return mine + [found for v in value.values() if isinstance(v, (dict, list)) for found in _named(v, names)]
    return [found for v in value for found in _named(v, names)] if isinstance(value, list) else []


def _texts(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    items = value.values() if isinstance(value, dict) else value if isinstance(value, list) else []
    return [text for item in items for text in _texts(item)]


def _fields(value: Any, path: str = "") -> list[tuple[str, Any]]:
    if isinstance(value, dict):
        return [found for k, v in value.items() for found in ((f"{path}.{k}".lstrip("."), v), *_fields(v, f"{path}.{k}".lstrip(".")))]
    return [found for v in value for found in _fields(v, f"{path}[]")] if isinstance(value, list) else []


def _filled(output: Any) -> frozenset[tuple[str, bool]]:
    return frozenset((path, bool(value)) for path, value in _fields(output))


def _always_empty(samples: list[Sample]) -> set[str]:
    fields = [found for s in samples for found in _fields(s.output)]
    return {path for path, value in fields if value in (None, [], {})} - {path for path, value in fields if value not in (None, [], {})}


def _neighbours(known: list[str]) -> list[str]:
    """Those between the known ids come first, then the nearest outside."""
    series: dict[tuple[str, int], list[int]] = {}
    for value in known:
        if m := re.fullmatch(r"(.*?)(\d{1,9})", value):
            series.setdefault((m[1], len(m[2])), []).append(int(m[2]))
    beside = []
    for (start, width), numbers in series.items():
        low, high = min(numbers), max(numbers)
        near = [n for n in range(max(low - NEIGHBOURS, 0), high + NEIGHBOURS + 1) if n not in numbers] if high - low < 1000 else []
        near.sort(key=lambda n: (not low < n < high, min(abs(n - k) for k in numbers)))
        beside += [f"{start}{n:0{width}d}" for n in near]
    return beside
