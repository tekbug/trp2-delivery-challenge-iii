#!/usr/bin/env python3
"""Put one bug at a time into a copy of the code and see whether the tests notice.

    .venv/bin/python scripts/plant_bugs.py

A bug that no test catches means a missing test. Exit code 1 when any bug survives. An unchanged copy goes first and must
pass: if it fails, every bug would look caught.
"""

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# tests/test_twin.py judges the mock, plants its own faults and takes minutes.
TESTS = ["tests/test_door.py", "tests/test_channel.py", "tests/test_contact.py", "tests/test_records.py"]

BUGS = [
    ("bearer secret not checked", "harness/signature.py",
     'if not hmac.compare_digest(authorization.encode(), f"Bearer {secret}".encode()):', "if False:"),
    ("signature not checked", "harness/signature.py",
     'return hmac.compare_digest(expected.encode(), parts.get("v1", "").encode())', "return True"),
    ("old calls accepted", "harness/signature.py", "abs(now - int(stamp)) > MAX_AGE_S", "False"),
    ("body size not limited", "harness/signature.py", "if len(body) > MAX_BODY_BYTES:", "if False:"),
    ("unknown hostnames refused", "harness/door.py", "enable_dns_rebinding_protection=False", "enable_dns_rebinding_protection=True"),
    ("a repeated order starts again", "harness/door.py", "if is_new:\n", "if True:\n"),
    ("runs share a product", "harness/door.py", "f'{run_id}/{order_id}'", "f'{order_id}'"),
    ("a change to an unknown product is accepted", "harness/door.py",
     "if not product_id or not self.store.has_product(product_id):", "if False:"),
    ("a change does not wait for the first build", "harness/orders.py", "async with self._turn[order.product_id]:", "if True:"),
    ("tokens shown in the failure note", "harness/orders.py", 'text = text.replace(secret, "[hidden]")', "pass"),
    ("unfinished orders forgotten on restart", "harness/door.py", "        self.orders.resume()\n", ""),
    ("finished orders started again on restart", "harness/store.py", '("live", "failed")\n', '("failed",)\n'),
    ("the stored answer is ignored", "harness/channel.py", 'if row["answer"]:', "if False:"),
    ("each caller starts its own work", "harness/channel.py", "if key not in self._working:", "if True:"),
    ("the deadline is ignored", "harness/channel.py", "timeout=self.answer_within_s)", "timeout=None)"),
    ("the first answer can change", "harness/store.py", ' and answer is null",', '",'),
    ("a failing product is not tried again", "harness/channel.py", "if time.monotonic() + pause > give_up_at:", "if True:"),
    ("unfinished deliveries forgotten on restart", "harness/door.py", "        self.channel.resume()\n", ""),
    ("the live version is read once", "harness/channel.py",
     "        while True:\n", "        fixed = self.store.live_release(product_id)\n        while True:\n"),
    ("an earlier version cannot go live again", "harness/store.py",
     'on conflict (product_id, version) do update set live = 1', 'on conflict do nothing --'),
    ("the old version stays live after a switch", "harness/store.py",
     'self.db.execute("update releases set live = 0 where product_id = ?", (release["product_id"],))', "pass"),
]
BUGS += [
    ("the real cause of a failure is hidden", "harness/orders.py", "if isinstance(e, BaseExceptionGroup):", "if False:"),
    ("the world's HTTP status is lost", "harness/world.py", "refusals.append(response.status_code)", "pass"),
    ("tokens written to the contact record", "harness/contact.py",
     "without_secrets(json.dumps(seen, indent=2, ensure_ascii=False), order)", "json.dumps([seen, order.world.model_dump()])"),
    ("the stand-in claims it handled the request", "harness/contact.py", '"status": "deferred"', '"status": "handled"'),
    ("the stand-in is released as a product", "harness/contact.py", "Contract check only. No product was built: this", "This"),
    ("look does not wait", "harness/contact.py", "await asyncio.Event().wait()", "return"),
    ("a change is reported as a new build", "harness/contact.py", "            if is_change:\n", "            if False:\n"),
]
BUGS += [
    ("an order may pass its cap", "harness/store.py", "if left is not None and most_usd > left:", "if False:"),
    ("a stage that hides its cost is free", "harness/store.py", "coalesce(cost_usd, most_usd)", "coalesce(cost_usd, 0)"),
    ("the run's budget is ignored", "harness/store.py", '("run", caps.run_usd, (order.run_id,))', '("run", None, (order.run_id,))'),
    ("a failed stage is recorded as passed", "harness/orders.py", 'work.outcome, work.note = "failed", work.note or type(e).__name__', "pass"),
    ("secrets written to the trace", "harness/trace.py", 'line = line.replace(secret, "[hidden]")', "pass"),
    ("secrets forgotten after a restart", "harness/store.py", "            self.trace.hide(*secrets_of(self._order(row)))\n", "            pass\n"),
    ("failed attempts left out of the trace", "harness/store.py", "        if error:\n", "        if False:\n"),
    ("a client's name inside the harness", "harness/channel.py", "import asyncio\n", "import asyncio\nCLIENT = 'Halden Trail'\n"),
]
# "Read once" needs a second edit, so that the fixed value is the one used.
ALSO = {"the live version is read once": ("if live := self.store.live_release(product_id):", "if live := fixed:")}


def run_tests(edits: list[tuple[str, str, str]]) -> str | None:
    """Apply the edits to a fresh copy and run the tests there. Returns the first failure, or None when all pass."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".venv", "var", "docs", ".env", "__pycache__", ".pytest_cache"))
        for file, old, new in edits:
            source = (copy / file).read_text()
            if source.count(old) != 1:
                sys.exit(f"the line to change is in {file} {source.count(old)} times, not once: {old}")
            (copy / file).write_text(source.replace(old, new))
        for file in {file for file, _, _ in edits}:
            compile((copy / file).read_text(), file, "exec")
        try:
            run = subprocess.run([sys.executable, "-m", "pytest", "-x", "-p", "no:cacheprovider", *TESTS], cwd=copy,
                                 capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            return "(the tests never finished)"
        if run.returncode == 0:
            return None
        failed = next((line for line in run.stdout.splitlines() if line.startswith("FAILED")), "(no test named)")
        return failed.split(" - ")[0].removeprefix("FAILED ")


def try_bug(bug: tuple[str, str, str, str]) -> str | None:
    name, file, right, wrong = bug
    return run_tests([(file, right, wrong)] + ([(file, *ALSO[name])] if name in ALSO else []))


def main() -> int:
    if failed := run_tests([]):
        print(f"The unchanged copy fails too, so nothing can be learned: {failed}")
        return 1
    print("control   the unchanged copy passes")
    with ThreadPoolExecutor(4) as pool:
        results = list(zip(BUGS, pool.map(try_bug, BUGS)))
    for (name, *_), caught_by in results:
        print(f"{'caught  ' if caught_by else 'SURVIVED'}  {name:46} {caught_by or ''}")
    caught = sum(bool(by) for _, by in results)
    print(f"\n{caught} of {len(results)} planted bugs caught")
    return 0 if caught == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
