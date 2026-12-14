#!/usr/bin/env python3
"""Put one bug at a time into a copy of the code and see whether the tests notice.

    .venv/bin/python scripts/plant_bugs.py

A bug that no test catches means a missing test. Exit code 1 when any bug survives.
"""

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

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
    ("the first answer can change", "harness/store.py", '" and answer is null", ', '"", '),
    ("a failing product is not tried again", "harness/channel.py", "if time.monotonic() + pause > give_up_at:", "if True:"),
    ("unfinished deliveries forgotten on restart", "harness/door.py", "        self.channel.resume()\n", ""),
    ("the live version is read once", "harness/channel.py",
     "        while True:\n", "        fixed = self.store.live_release(product_id)\n        while True:\n"),
    ("an earlier version cannot go live again", "harness/store.py",
     'on conflict (product_id, version) do update set live = 1', 'on conflict do nothing --'),
    ("the old version stays live after a switch", "harness/store.py",
     'self.db.execute("update releases set live = 0 where product_id = ?", (release["product_id"],))', "pass"),
]
# "Read once" needs a second edit, so that the fixed value is the one used.
ALSO = {"the live version is read once": ("if live := self.store.live_release(product_id):", "if live := fixed:")}


def try_bug(bug: tuple[str, str, str, str]) -> tuple[str, bool, str]:
    name, file, right, wrong = bug
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "var", "docs", "__pycache__", ".pytest_cache"))
        source = (copy / file).read_text()
        for old, new in [(right, wrong)] + ([ALSO[name]] if name in ALSO else []):
            if source.count(old) != 1:
                sys.exit(f"{name}: the line to change is in {file} {source.count(old)} times, not once")
            source = source.replace(old, new)
        (copy / file).write_text(source)
        compile(source, file, "exec")
        try:
            run = subprocess.run([sys.executable, "-m", "pytest", "-x", "-p", "no:cacheprovider", "tests/test_door.py", "tests/test_channel.py"], cwd=copy,
                                 capture_output=True, text=True, timeout=60)
            caught = run.returncode != 0
            first = next((l for l in run.stdout.splitlines() if l.startswith("FAILED")), "").split(" - ")[0]
        except subprocess.TimeoutExpired:
            caught, first = True, "(the tests never finished)"
        return name, caught, first.removeprefix("FAILED ")


def main() -> int:
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(try_bug, BUGS))
    for name, caught, by in results:
        print(f"{'caught  ' if caught else 'SURVIVED'}  {name:46} {by}")
    survived = sum(not caught for _, caught, _ in results)
    print(f"\n{len(results) - survived} of {len(results)} planted bugs caught")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
