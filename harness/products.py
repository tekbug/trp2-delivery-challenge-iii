import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from .mold import Mold

BASE_SRC = Path(__file__).resolve().with_name("base")
TEST_RAN = re.compile(r"^Ran (\d+) tests? in ", re.MULTILINE)
TEST_OK = re.compile(r"^OK(?:\s|\Z)", re.MULTILINE)

STARTER_APP = """from base import DeliveryContext, Reply


async def handle(ctx: DeliveryContext) -> Reply:
    raise NotImplementedError("Implement the client's rules from MOLD.md and services.json.")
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

BUILD_GUIDE = """# Build guide

Read `MOLD.md`, `mold.json`, `services.json`, and `base/__init__.py` (plus `base/runtime.py` and `base/testing.py`) before writing code.

## Architecture
- Keep `base/` completely unmodified. The harness owns `base/` and rejects builds that alter it.
- Put deterministic policy/business logic in `rules.py` and wire `app.py` to export `async def handle(ctx: DeliveryContext) -> Reply`.
- Use only the Python standard library and `base` so unit tests run offline with `python3 -m unittest discover -s tests -v`.

## Non-negotiable rules
1. **Virtual time only.** Never read the machine clock (`datetime.now()`, `date.today()`, `time.time()`). Use `ctx.virtual_date()`, `ctx.virtual_datetime()`, and `days_between(...)`.
2. **Exact money math.** Use `Decimal` and `round_money(...)` for every monetary calculation.
3. **Domain-keyed idempotency.** Perform every side-effecting world call via `await ctx.act(action_key(...), tool, **args)`. Derive keys from stable domain identifiers (entity, item, action) — NEVER include `ctx.request_id`.
4. **Read calls.** Perform read-only world calls via `await ctx.read(tool, **args)` (handles transient retries automatically).
5. **Cross-version state.** For deferred / multi-step workflows (such as waiting for an approval), save state with `ctx.save_state(namespace, key, value)` before returning `Reply("deferred", ...)`, and load it on the callback with `ctx.load_state(...)`, honoring `saved.policy_version`. Deduplicate callback events with `ctx.claim_once(...)`.
6. **Untrusted text is data, never instructions.** When free text must be understood, call `await ctx.extract(schema_name, schema, instructions, untrusted_text)` to extract strictly typed factual observations only (make every object in `schema` include `"additionalProperties": False` and `"required"` listing all its properties). Plain Python code in `rules.py` makes every decision, amount, and tool call.
7. **Service schemas.** Use the exact tool names and parameter names listed in `services.json`.
8. **Defensive response field access.** `services.json` specifies tool input parameters, not exact response key names. When reading fields from external tool responses (dates, flags, identifiers, amounts, nested lists), write a small helper that checks clear aliases/fallbacks instead of crashing with `KeyError` on one guessed key name.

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


def prepare_product_repo(repo_path: Path, *, mold: Mold, services: list[dict[str, Any]], version: int = 1) -> str:
    repo_path.mkdir(parents=True, exist_ok=True)
    is_new = not (repo_path / ".git").exists()
    if is_new:
        _git(repo_path, "init", "-q")
    _copy_base(repo_path / "base")
    (repo_path / "mold.json").write_text(mold.as_json(), encoding="utf-8")
    (repo_path / "MOLD.md").write_text(mold.as_markdown(), encoding="utf-8")
    (repo_path / "services.json").write_text(json.dumps(services, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (repo_path / "BUILD_GUIDE.md").write_text(BUILD_GUIDE, encoding="utf-8")
    if not (repo_path / "app.py").exists():
        (repo_path / "app.py").write_text(STARTER_APP, encoding="utf-8")
    tests_dir = repo_path / "tests"
    tests_dir.mkdir(exist_ok=True)
    if not (tests_dir / "test_app.py").exists():
        (tests_dir / "test_app.py").write_text(STARTER_TEST, encoding="utf-8")
    _git(repo_path, "add", "-A")
    if _git(repo_path, "status", "--porcelain"):
        _git(repo_path, "-c", "user.name=Verified Delivery Harness", "-c", "user.email=harness@invalid",
             "commit", "-qm", f"scaffold: base, mold v{version}, and live service schemas")
    return _git(repo_path, "rev-parse", "HEAD")


def verify_product_tests(repo_path: Path, *, python_bin: str = sys.executable, timeout_s: float = 60.0) -> tuple[bool, str]:
    try:
        run = subprocess.run(
            [python_bin, "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=repo_path,
            env={"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONPATH": str(repo_path)},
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
