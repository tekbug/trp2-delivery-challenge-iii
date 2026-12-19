"""Uses the client's practice copy, where nothing is real, to see what their services answer. The list of tools says what goes
in and never what comes out, and an app built on a guess fails on its first real request."""

import asyncio
import json
import re
from functools import partial
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

from .models import EVERY_MODEL, FirstThatAnswers, ModelFailed, Offer, OutOfMoney, Purse, Upstream
from .mold import Conversation, Mold
from .orders import OrderRun, without_secrets
from .world import WorldClient, WorldError, entering

KEY = "idempotency_key"
PAGE_CHARACTERS = 200
SHOWN_CHARACTERS = 1500
SAMPLES_OF_EACH = 3
MOST_SAMPLES_OF_EACH = 8
MOST_RECORDS_NAMED = 40
WORD = re.compile(r"[a-z]+(?:_[a-z]+)*|[A-Z]+(?:_[A-Z]+)*")
NEIGHBOURS = 12
TRIES_FOR_EACH = 6
FAR_TOO_MUCH = 10**8
WORDS = "practice"
LONGEST_NAME = 60
NO_SUCH_ID = "none-such-0"
FIRST_RECORDS = ("PT-1", "PO-1")
UNAVAILABLE = re.compile(r"\b50[234]\b|unavailable|timed? ?out", re.IGNORECASE)
MENTIONS_A_NAME = re.compile(r"\b(practice|sample|example)\b|#\w|\b(?=\w*[A-Za-z])(?=\w*\d)[\w-]{2,}\b|\b[A-Z]{2,}-\d+", re.IGNORECASE)

TRIER = f"""You try out a client's services on their practice copy. Nothing there is real, and all of it is put back afterwards. An app will \
be built from what you find: its builder knows what each service takes, and only your calls show what it answers.

- Get one successful answer from every tool in the list. Some have answered already. The answers give you the ids, names and amounts that other \
calls need.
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
                 models: tuple[Offer, ...] = EVERY_MODEL, most_usd: float = 0.08, rounds: int = 5,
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
            purse.reports_to(partial(run.spent, work))
            try:
                async with asyncio.timeout(self.seconds), entering(run.order.world.mcp_url, run.order.world.factory_token) as world:
                    await world.call("practice_reset")
                    try:
                        samples += await read_what_needs_no_id(world, services)
                        samples += await read_what_searches_find(world, services, samples)
                        samples += await read_the_first_records(world, services)
                        samples += await read_what_they_named(world, services, records_named(run))
                        samples += await read_the_neighbours(world, services, samples)
                        marked = names_with_marks(run)
                        await do_everything_once(world, services, samples, marked)
                        samples += await see_the_refusals(world, services, samples, marked)
                        try:
                            await self._try_the_rest(world, run, mold, services, samples, purse)
                        except (OutOfMoney, ModelFailed) as e:
                            ended = f" It ended early: {e}."
                            if self.stop_file.exists():
                                raise
                        await do_everything_once(world, services, samples, names_with_marks(run))
                        samples += await read_the_neighbours(world, services, samples)
                    finally:
                        await world.call("practice_reset")
            except (TimeoutError, OutOfMoney, ModelFailed, WorldError) as e:
                ended = ended or f" It ended early: {str(e) or type(e).__name__}."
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
        was_told = False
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
                if was_told or not missing:
                    return
                was_told = True
                setting += "\n\nYou sent no new call although some tools have never answered. Send one for each of them."
                continue
            for tool, args in new[:12]:
                samples.append(await _call(world, known[tool], args, number=len(samples)))
                if (other := without_marks(samples[-1])) and not any((s.tool, s.args) == (tool, other) for s in samples):
                    samples.append(await _call(world, known[tool], other, number=len(samples)))


async def read_what_needs_no_id(world: WorldClient, services: list[dict[str, Any]]) -> list[Sample]:
    """Lists first, then everything the lists name, such as each page of a handbook, also where one service gives both, the list when it is
    asked for nothing and a page when it is asked for one. No model is asked."""
    reads = {s["name"]: s for s in services if KEY not in _inputs(s)}
    samples = [await _call(world, s, {}) for s in reads.values() if not _needed(s)]
    for tool, service in reads.items():
        if len(_needed(service)) != 1:
            continue
        name, family = _needed(service)[0], tool.split("_")[0]
        lists = [s.output for s in samples if not s.error and not s.args and s.tool.split("_")[0] == family]
        for value in list(dict.fromkeys(_named(lists, (name, "id", "slug", "name"))))[:12]:
            samples.append(await _call(world, service, {name: value}))
    for tool, service in reads.items():
        if _needed(service) or len(optional := [*_inputs(service)]) != 1:
            continue
        own = [s.output for s in samples if s.tool == tool and not s.error and not s.args]
        for value in list(dict.fromkeys(_named(own, (optional[0],))))[:12]:
            samples.append(await _call(world, service, {optional[0]: value}))
    return samples


async def read_what_searches_find(world: WorldClient, services: list[dict[str, Any]], samples: list[Sample]) -> list[Sample]:
    """Search and list tools often answer empty to 'practice', while an empty string or common letter returns real practice record IDs. No model is asked."""
    found: list[Sample] = []
    probes = ("", "a", "e", "1")
    for service in services:
        if KEY in _inputs(service):
            continue
        needed = _needed(service)
        inputs = _inputs(service)
        if len(needed) != 1:
            continue
        param = needed[0]
        about = inputs.get(param) or {}
        if about.get("type", "string") != "string" or about.get("enum") or param.endswith("_id"):
            continue
        for probe in probes:
            if any((s.tool, s.args) == (service["name"], {param: probe}) for s in (*samples, *found)):
                continue
            sample = await _call(world, service, {param: probe})
            found.append(sample)
            if not sample.error and any(v for _, v in _fields(sample.output) if isinstance(v, list) and v):
                break
    return found


async def read_the_first_records(world: WorldClient, services: list[dict[str, Any]]) -> list[Sample]:
    """Sim Hours numbers the records of a practice copy this way, and neither the client nor the list of tools says so."""
    asked = [(s, _needed(s)[0], value) for s in services if KEY not in _inputs(s) and len(_needed(s)) == 1 for value in FIRST_RECORDS]
    return [sample for s, name, value in asked if name.endswith("_id") and not (sample := await _call(world, s, {name: value})).error]


def records_named(run: OrderRun) -> list[str]:
    """The ids that the client's people mentioned, such as AB-7, with those between when they said AB-7 to AB-12."""
    said = " ".join(s.words for s in Conversation(run.order.client_name, run.order.request_text, {}, run.answers()).said().values())
    found = []
    for start, first, last in re.findall(r"\b([A-Za-z]\w*-)(\d{1,9})\b(?:\s*(?:to|until|through|-|–)\s*\1?(\d{1,9})\b)?", said):
        numbers = range(int(first), min(int(last or first), int(first) + MOST_RECORDS_NAMED) + 1) or [int(first)]
        found += [f"{start}{n:0{len(first)}d}" for n in numbers]
    return list(dict.fromkeys(found))[:MOST_RECORDS_NAMED]


async def read_what_they_named(world: WorldClient, services: list[dict[str, Any]], ids: list[str]) -> list[Sample]:
    """Each id goes to every service that reads one thing. The first of a series that is refused says that the others are not there either."""
    found = []
    for service in (s for s in services if KEY not in _inputs(s) and len(_needed(s)) == 1):
        name, not_here = _needed(service)[0], set()
        for value in ids:
            series = value.rpartition("-")[0]
            if series in not_here:
                continue
            sample = await _call(world, service, {name: value})
            if sample.error or not any(v for _, v in _fields(sample.output) if not isinstance(v, (dict, list)) and v != value):
                not_here.add(series)
            else:
                found.append(sample)
    return found


async def do_everything_once(world: WorldClient, services: list[dict[str, Any]], samples: list[Sample], marked: list[str]) -> None:
    """Every service that has not answered yet is called with what the answers so far hold, until no more of them answer. No model is asked."""
    while missing := never_answered(services, samples):
        for service in (s for s in services if s["name"] in missing):
            for args in _ways_to_call(service, samples, marked):
                if any((s.tool, s.args) == (service["name"], args) for s in samples):
                    continue
                samples.append(await _call(world, service, args, number=len(samples)))
                if not samples[-1].error:
                    break
        if never_answered(services, samples) == missing:
            break


async def see_the_refusals(world: WorldClient, services: list[dict[str, Any]], samples: list[Sample], marked: list[str] = ()) -> list[Sample]:
    """An amount far above what is left, an id that nobody has, and a #marked name where the stripped form worked. No model is asked."""
    refused = []
    marked_set = set(marked)
    for service in services:
        done = next((s for s in samples if s.tool == service["name"] and not s.error), None)
        for name, about in _inputs(service).items():
            if done and KEY in _inputs(service) and about.get("type") == "integer" and "maximum" not in about and name in done.args:
                refused.append(await _call(world, service, done.args | {name: FAR_TOO_MUCH}, number=len(samples) + len(refused)))
        if done and KEY not in _inputs(service) and len(_needed(service)) == 1 and (name := _needed(service)[0]).endswith("_id"):
            refused.append(await _call(world, service, {name: NO_SUCH_ID}))
        if done and marked_set:
            for k, v in done.args.items():
                if isinstance(v, str) and v in marked_set and not any((s.tool, s.args) == (service["name"], done.args | {k: f"#{v}"}) for s in (*samples, *refused)):
                    probe = await _call(world, service, done.args | {k: f"#{v}"}, number=len(samples) + len(refused))
                    if probe.error:
                        refused.append(probe)
    return refused


def _ways_to_call(service: dict[str, Any], samples: list[Sample], marked: list[str]) -> list[dict[str, Any]]:
    """The inputs of one call must come from one record, so each record that was read gives its own way. The fullest records come first."""
    needed = [n for n in _needed(service) if n != KEY]
    records = [s for s in samples if not s.error]
    ways = []
    for record in sorted(records, key=lambda s: -sum(bool(_values(s, n)) for n in needed)):
        choices = [_choices(name, _inputs(service)[name], record, records, marked, is_read=KEY not in _inputs(service)) for name in needed]
        ways += [{n: c[min(i, len(c) - 1)] for n, c in zip(needed, choices)} for i in range(max(map(len, choices), default=1))]
    return [w for i, w in enumerate(ways) if w not in ways[:i]][:TRIES_FOR_EACH]


def _choices(name: str, about: dict[str, Any], record: Sample, records: list[Sample], marked: list[str], *, is_read: bool) -> list[Any]:
    if about.get("enum"):
        return about["enum"]
    if about.get("type") == "boolean":
        return [False, True]
    if about.get("type") in ("integer", "number"):
        return [min(about.get("maximum", 100), 10_000)] if is_read else [max(about.get("minimum", 1), 1)]
    if about.get("type") == "array":
        return [[]]
    seen = _values(record, name) or [v for r in records for v in _values(r, name)][:TRIES_FOR_EACH]
    if seen or name.endswith("_id"):
        return [*seen, *marked[:2]] or [WORDS]
    ids = [v for _, v in _fields(record.output) if isinstance(v, str) and re.fullmatch(r"(?=.*\d)[\w-]{2,40}", v)] if is_read else []
    return [*ids[:2], WORDS, *marked[:2]]


def _values(record: Sample, name: str) -> list[Any]:
    plural = f"{name}s"
    named: list[Any] = [v for k, v in record.args.items() if k == name]
    for path, v in _fields(record.output):
        leaf = path.rpartition(".")[2]
        if leaf == name:
            named.append(v)
        elif leaf == plural and isinstance(v, list):
            named.extend(x for x in v if isinstance(x, str))
    return list(dict.fromkeys(v for v in named if isinstance(v, str) and 0 < len(v) <= LONGEST_NAME))


def names_with_marks(run: OrderRun) -> list[str]:
    """People write #sales, and the services mostly know it as sales."""
    said = Conversation(run.order.client_name, run.order.request_text, {}, run.answers()).said()
    found = [m for s in said.values() for m in re.findall(r"(?<!\w)#([A-Za-z][\w-]+)", s.words)]
    return list(dict.fromkeys(found))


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
    marked = refused.error and [k for k, v in refused.args.items() if isinstance(v, str) and re.match(r"[#@]\w", v)]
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


def ungrounded_tools(services: list[dict[str, Any]], samples: list[Sample]) -> list[str]:
    """Read-only services with zero successful answers in `samples`: their output shape is unknown until live traffic."""
    answered = {s.tool for s in samples if not s.error}
    return [s["name"] for s in services if KEY not in _inputs(s) and s["name"] not in answered]


def words_seen(samples: list[Sample]) -> dict[str, dict[str, list[str]]]:
    """The words that each service uses for a state, a type or a reason: {tool: {field: [words]}}. What we sent ourselves does not count."""
    seen: dict[str, dict[str, list[str]]] = {}
    for s in samples:
        for path, word in _words(s):
            words = seen.setdefault(s.tool, {}).setdefault(path, [])
            if word not in words:
                words.append(word)
    return seen


def words_never_seen(tool: str, answer: Any, seen: dict[str, dict[str, list[str]]], allowed: frozenset[str] = frozenset()) -> list[str]:
    """The words of a made-up answer that the real service never used in that field, with those that it did use. `allowed` are real for another reason."""
    real = seen.get(tool, {})
    return [f"{path} is {word!r}, seen: {', '.join(real[path])}" for path, word in _words(Sample(tool=tool, args={}, output=answer))
            if path in real and word not in real[path] and word not in allowed]


def _words(s: Sample) -> list[tuple[str, str]]:
    sent = {v for v in s.args.values() if isinstance(v, str)} | {WORDS}
    return [] if s.error else [(path, v) for path, v in _fields(s.output) if isinstance(v, str) and v not in sent and len(v) <= LONGEST_NAME and WORD.fullmatch(v)]


def chosen(samples: list[Sample]) -> list[Sample]:
    """For each tool the answers that differ most in shape, those with a word that no earlier one has, and each kind of refusal once."""
    picked: list[Sample] = []
    for tool in dict.fromkeys(s.tool for s in samples):
        mine, shapes, refusals, words = [s for s in samples if s.tool == tool], [], set(), set()
        for s in mine:
            if s.error and (kind := " ".join(re.findall(r"[A-Za-z_]{3,}", s.error))[:60]) not in refusals:
                refusals.add(kind)
                picked.append(s)
            elif not s.error:
                shape, new_words = _filled(s.output), set(_words(s)) - words
                shown = [p for p in picked if p.tool == tool and not p.error]
                is_another_shape = shape not in shapes and (len(shapes) < SAMPLES_OF_EACH or _always_empty(shown) - _always_empty([*shown, s]))
                if is_another_shape or (new_words and len(shown) < MOST_SAMPLES_OF_EACH):
                    shapes.append(shape)
                    words |= new_words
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


def fields_never_missing(tool: str, answer: Any, samples: list[Sample], *, min_real: int = 2) -> list[str]:
    """The fields that every real answer of the service fills and a made-up answer lacks, each at its shallowest. Two real answers at least
    by default, or one for a tool that had no practice sample before live traffic."""
    real = [s.output for s in samples if s.tool == tool and not s.error]
    if len(real) < min_real:
        return []
    always = set.intersection(*({path for path, value in _fields(output) if value not in (None, [], {}, "")} for output in real))
    missing = sorted(always - {path for path, _ in _fields(answer)})
    return [p for p in missing if not any(p.startswith((f"{q}.", f"{q}[")) for q in missing)]


def _kind(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if isinstance(value, list):
        return "list"
    if isinstance(value, dict):
        return "dict"
    return type(value).__name__


def types_unlike_real(tool: str, answer: Any, samples: list[Sample]) -> list[str]:
    """Fields whose JSON value type differs from every real non-null answer (for example float dollars vs int cents, or str vs int)."""
    real = [s.output for s in samples if s.tool == tool and not s.error]
    if not real:
        return []
    seen_types: dict[str, set[str]] = {}
    for output in real:
        for path, value in _fields(output):
            if value is not None:
                seen_types.setdefault(path, set()).add(_kind(value))
    mismatches: list[str] = []
    for path, value in _fields(answer):
        if value is None or path not in seen_types:
            continue
        actual = _kind(value)
        if actual not in seen_types[path]:
            mismatches.append(f"{path} is {actual}, real is {'/'.join(sorted(seen_types[path]))}")
    return list(dict.fromkeys(mismatches))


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
