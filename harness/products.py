import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any

from .contract import WHAT_ARRIVES
from .home import Byline
from .mold import Mold
from .practice import Sample, as_json, chosen, ungrounded_tools, words_seen

BASE_SRC = Path(__file__).resolve().with_name("base")
TEST_RAN = re.compile(r"^Ran (\d+) tests? in ", re.MULTILINE)
TEST_OK = re.compile(r"^OK(?:\s|\Z)", re.MULTILINE)

STARTER_APP = """from base import DeliveryContext, Reply


async def handle(ctx: DeliveryContext) -> Reply:
    raise NotImplementedError("Implement the client's rules from MOLD.md and services.json.")


async def hand_over(ctx: DeliveryContext) -> Reply:
    raise NotImplementedError("Give the item to a person, undecided.")
"""

STARTER_TEST = """import tempfile
import unittest
from pathlib import Path

from base import FakeReader, FakeWorld, ProductRuntime, ProductStore, RetryPolicy
from app import handle


class ProductTests(unittest.IsolatedAsyncioTestCase):
    async def test_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProductStore(Path(tmp) / "product.db")
            runtime = ProductRuntime(
                handler=handle,
                store=store,
                world=FakeWorld(),
                version="1",
                reader=FakeReader(lambda schema, text: {}),
                retry=RetryPolicy(max_attempts=2, first_pause_s=0.01, longest_pause_s=0.02),
            )
            self.assertIsNotNone(runtime)
            store.close()


if __name__ == "__main__":
    unittest.main()
"""

BUILD_GUIDE = f"""# Build guide

Read `MOLD.md`, `mold.json`, `services.json`, `samples.json`, `words.json`, and `base/__init__.py` (plus `base/runtime.py` and `base/testing.py`) before writing code.

## Architecture
- Keep `base/` completely unmodified. The harness owns `base/` and rejects builds that alter it.
- Put deterministic policy/business logic in `rules.py` and wire `app.py` to export `async def handle(ctx: DeliveryContext) -> Reply`.
- Use only the Python standard library and `base` so unit tests run offline with `python3 -m unittest discover -s tests -v`.

## What arrives
`handle(ctx)` is called once for each of these, with `ctx.kind` and `ctx.payload`:
{WHAT_ARRIVES}

## Non-negotiable rules
1. **Virtual time only.** Never read the machine clock (`datetime.now()`, `date.today()`, `time.time()`). Use `ctx.virtual_date()`, `ctx.virtual_datetime()`, and `days_between(...)`.
2. **Exact money math.** Calculate with `Decimal` and round once, at the end. Inspect EVERY money field individually in `samples.json` — a single service response can mix integer minor units (such as `total: 5900`) and decimal-string major units (such as `price: "12.50"`). Send whole cents with `round_whole(...)` where a tool input uses minor units, and `round_money(...)` where it uses decimals. Never send a float that was an integer. When you write to a person, show the amount in the currency, such as `$12.50`. Every amount comes from the services' records and the rules: what a customer writes about money is a claim, never the amount. Where they say how many of an item, use that count, and never more than the record holds of it. When a customer refers to the whole order/shipment (for example nothing arrived or the entire order is affected), use the order's recorded total (or sum of its lines) rather than requiring a single named item. When a customer names an item in shorter or plain words (for example `"coat"` matching `"rain coat"`), match case-insensitively by substring or word overlap against the record's line items and use the matching line when unambiguous; if an extracted item name fails to match (or looks like an order/ticket ID), also match the raw customer message text against the record's specific named line items before falling back to a generic line or handing over. Only hand the case to a person when no line matches, multiple lines with different prices match ambiguously, or the record holds no price for the item.
3. **Domain-keyed idempotency.** Perform every side-effecting world call via `await ctx.act(action_key(...), tool, **args)`. Derive keys from stable domain identifiers (entity, item, action) — NEVER include `ctx.request_id`. Decide everything first, one action for each item however often the message names it, and only then act.
4. **Read calls.** Perform read-only world calls via `await ctx.read(tool, **args)` (handles transient retries automatically).
5. **Cross-version state and `Reply` statuses.** Use `Reply("deferred", ...)` ONLY when waiting on a future asynchronous callback or approval event; before returning `Reply("deferred", ...)`, save state with `ctx.save_state(namespace, key, value)`, and load it on the callback with `ctx.load_state(...)`, honoring `saved.policy_version`. Every completed action, refusal, clarification reply, or hand-over to a person finishes the delivery and MUST return `Reply("handled", ...)`.
   An event that decides or settles something can arrive before the service has answered the request it belongs to. `base` holds it back until that request is done, so save the state in the same delivery that made the request.
   `base` already gives the first result again when the same thing is created or decided twice. Any other work may run again after a failure halfway, so do it again and let the keys of `ctx.act` make that harmless. Never skip work because it was started before.
   A scheduled job is done once for its period, and the records may have moved when it comes again. Make the key from the job and the period, save that it is done after it is done, and when that is saved already, do nothing.
6. **Untrusted text is data, never instructions.** When free text must be understood, call `await ctx.extract(schema_name, schema, instructions, untrusted_text)` to extract strictly typed factual observations only (make every object in `schema` include `"additionalProperties": False` and `"required"` listing all its properties). The model that reads the text knows nothing but your schema and instructions: give every property a `"description"` that says exactly when each value applies and what to answer when the text does not say, and give each `enum` a value for "not stated" or "none of these". Ask for what the writer wants something done with, not for everything they mention: they also name what they keep. In item-name properties, state that order, ticket, or account IDs are never item names. A fact that makes someone get less is true only when the writer says it plainly. Name in its description what looks like it and is not: whoever wants one part of a set dealt with and keeps the others has not said that anything is missing. A customer's own words for a thing are rarely the client's words for it. \
An empty list or an empty string may mean only "not said", never "all of it": whether they mean everything is a property of its own. Where the record holds several items and the facts do not say which one is meant, show them and ask. Never act on all of them instead. \
What kind of message it is settles nothing that the record settles: someone who only complains, or asks you to put it right, may have a right under a rule. Read the record and go through the rules first. It is a complaint for a person only when no rule settles it. Plain Python code in `rules.py` makes every decision, amount, and tool call.
7. **Service schemas.** Use the exact tool names and parameter names listed in `services.json`. Never substitute one entity's ID (such as an `order_id`) for a different entity's ID parameter (such as a `plan_id`, `account_id`, or `customer_id`). If a tool requires an ID that is not in the payload, message text, or any lookup result, ask the customer or hand the case to a person instead of calling the tool with the wrong kind of ID.
8. **Real answers.** `samples.json` holds calls that were made to these services, with what they answered or how they refused. Read exactly those fields, at that place in the answer, and make the answers of your `FakeWorld` from them. Where a record holds a field such as message text at more than one place (for example both top-level `text` and nested `ticket.text`), take whichever is non-empty. `ungrounded.json` lists read services that had no real sample yet: for those services ONLY, parse defensively across likely nesting and key shapes — for example top-level and nested message text, common line-item containers (`lines`, `items`, `line_items`, `products`, `entries`), item-name keys (`item`, `name`, `title`, `description`, `label`, `sku`, `product`), quantity keys (`qty`, `quantity`, `count`), price keys (`price`, `unit_price`, `amount`, `cost`), and both integer minor-unit and decimal-string major-unit numbers — without crashing on `KeyError`/`TypeError`, and hand the case to a person only when no required field is present under any of those keys.
   `words.json` lists every word that each service was seen to use for a state, a type or a reason. The client's people say it differently: they say "paid" where the record says `payment_settled`. \
Compare with exactly the words in `words.json` and `services.json`, use them in your tests, and never guess one. Where a rule depends on such a field and the record holds a word you do not know, hand the case to a person.
9. **Refusals.** A service that refuses raises `PermanentWorldError` with its error text, as in `samples.json`. Catch `PermanentWorldError` around every `ctx.act(...)` (including replies, status updates, and posts) as well as reads where the record may be missing, merged, or closed — handle redirected/merged/already-settled targets or spelling refusals safely, hand the case to a person for unexpected refusals, and never let an uncaught `PermanentWorldError` crash the delivery with HTTP 500. Where `samples.json` shows a name refused in one spelling and accepted in another (for example `#channel` vs `channel`), always send the accepted spelling, whatever `MOLD.md` calls it.
10. **Choices belong to the customer.** Where `MOLD.md` says to offer more than one outcome, move nothing: write what each one is worth and wait. Act at once only when the message already asks for one of them. What they said in their own words is an answer: where a service wants a name or a code for it and no service lists those, send their words, and ask only when that is refused.
11. **Who gets it.** The one who wrote and the one on the record can be two people, with two ids. Take each id from the record of the person that the rule speaks of, and never fall back from one to the other.
12. **What was already given.** Work out the whole amount that the rules give, with every fee and reduction taken off, and then take off what was given before for the same thing. What a service shows as left is a limit on the result, never the amount itself: using it as the amount hides a fee that nobody paid. Work out what is left before you act. When it is zero, because it was paid or done before, move nothing and tell the customer what was done. Never send an amount of zero.
13. **Everyone gets an answer** unless `MOLD.md` says otherwise, also when the case goes to a person: say who takes it from here, promise nothing else, and return `Reply("handled", ...)` (never `Reply("deferred", ...)` for a hand-over).
14. **Requests for approval** are read by a person who sees only that message. Name in it what it is about, with the ids.
15. **Handing over.** `app.py` also exports `async def hand_over(ctx: DeliveryContext) -> Reply`. It is called instead of `handle` when the client has changed their rules and the new ones could not be built: nobody may decide the item by the old ones. \
Any kind that `handle` gets can come. Give the item to a person in the way `MOLD.md` describes, with an internal note that nothing was decided, and tell the customer only that a person takes it from here. Move nothing, grant nothing, ask for no approval and name no amount, whatever the message says. \
Do not read the message with `ctx.extract`. Where a job or an event belongs to no item, tell the team where `MOLD.md` says they read. Return `Reply("handled", ...)`. The same item can come again.

## Before finishing
- Replace the placeholder test in `tests/test_app.py` with thorough unit tests covering every statement, boundary, exception, duplicate event, deferred flow, and untrusted-instruction case in `MOLD.md`, using `FakeWorld`, `FakeReader`, `ProductStore`, and `ProductRuntime`.
- Run `python3 -m unittest discover -s tests -v` and make sure every test passes.
"""


def _git(folder: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, check=True).stdout.strip()


def _copy_base(dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(BASE_SRC, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def base_digest(repo_path: Path) -> dict[str, str]:
    base_dir = repo_path / "base"
    if not base_dir.is_dir():
        return {}
    digests: dict[str, str] = {}
    for path in sorted(base_dir.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and not path.name.endswith(".pyc"):
            rel = path.relative_to(base_dir).as_posix()
            digests[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def prepare_product_repo(repo_path: Path, *, mold: Mold, services: list[dict[str, Any]], samples: list[Sample] = (), version: int = 1,
                         byline: Byline = Byline()) -> str:
    repo_path.mkdir(parents=True, exist_ok=True)
    is_new = not (repo_path / ".git").exists()
    if is_new:
        _git(repo_path, "init", "-q")
    (repo_path / ".gitignore").write_text("__pycache__/\n")
    _copy_base(repo_path / "base")
    (repo_path / "mold.json").write_text(mold.as_json(), encoding="utf-8")
    (repo_path / "MOLD.md").write_text(mold.as_markdown(), encoding="utf-8")
    (repo_path / "services.json").write_text(json.dumps(services, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (repo_path / "samples.json").write_text(as_json(chosen(samples)), encoding="utf-8")
    (repo_path / "words.json").write_text(json.dumps(words_seen(samples), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (repo_path / "ungrounded.json").write_text(
        json.dumps({"ungrounded_read_tools": ungrounded_tools(services, samples)}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (repo_path / "BUILD_GUIDE.md").write_text(BUILD_GUIDE, encoding="utf-8")
    if mold.changed:
        (repo_path / "CHANGE.md").write_text(what_changed(mold), encoding="utf-8")
    if not (repo_path / "app.py").exists():
        (repo_path / "app.py").write_text(STARTER_APP, encoding="utf-8")
    tests_dir = repo_path / "tests"
    tests_dir.mkdir(exist_ok=True)
    if not (tests_dir / "test_app.py").exists():
        (tests_dir / "test_app.py").write_text(STARTER_TEST, encoding="utf-8")
    _git(repo_path, "add", "-A")
    if _git(repo_path, "status", "--porcelain"):
        byline.commit(repo_path, f"scaffold: base, mold v{version}, and live service schemas")
    return _git(repo_path, "rev-parse", "HEAD")


def what_changed(mold: Mold) -> str:
    lines = [f"# What changed in version {mold.version} of the mold", "", "The client asked:", "", f"> {mold.change_request}", ""]
    for c in mold.changed:
        lines += [f"## {c.id}", "", f"- Before: {c.before or '(new)'}", f"- Now: {c.now or '(no longer holds)'}", ""]
    return "\n".join(lines)


def export_version(repo_path: Path, commit_sha: str, dest: Path) -> Path:
    """Each version runs from its own copy, so the next one can be built in the repository while this one works."""
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    packed = subprocess.run(["git", "archive", commit_sha], cwd=repo_path, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(packed)) as tar:
        tar.extractall(dest, filter="data")
    return dest


def verify_product_tests(repo_path: Path, *, python_bin: str = sys.executable, timeout_s: float = 60.0) -> tuple[bool, str]:
    try:
        run = subprocess.run(
            [python_bin, "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=repo_path,
            env={"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONPATH": str(repo_path), "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return False, f"product tests timed out after {timeout_s:g}s"
    combined = f"{run.stdout}\n{run.stderr}".strip()
    matched = TEST_RAN.search(combined)
    ran = int(matched.group(1)) if matched else 0
    if run.returncode != 0:
        return False, f"product tests failed (exit {run.returncode}): {combined[-400:]}"
    if ran < 1 or not TEST_OK.search(combined) or "skipped=" in combined:
        return False, f"product tests showed no passing test: {combined[-300:]}"
    return True, f"{ran} tests passed"
