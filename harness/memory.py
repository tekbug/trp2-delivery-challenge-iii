"""What one order teaches the next about the models: who failed, who was slow, how much of a prompt each really caches.

The router (router/src/memory.ts) reads and adds to a file inside the builder's container, where the builder's own commands
could write to it too. So a build gets a copy, and only well-formed new lines come back: a model's name, numbers and four
fixed words. A client's data cannot travel from one product to another this way, and a lie can only change who is asked
first, never a floor, a limit or the judge.
"""

import json
import math
import shutil
import time
from pathlib import Path

NAME = "models.jsonl"
WHY = ("missing", "busy", "slow", "broken")
NUMBERS = ("at", "s", "could", "cached")
MOST_LINES = 2_000  # far more calls than one build can pay for


class ModelMemory:
    def __init__(self, path: Path, models: list[str]):
        self.path = path
        self.models = frozenset(models)

    def lend(self, folder: Path) -> Path:
        """Put a copy where a build can use it. The router finds it through ROUTER_MEMORY."""
        copy = folder / NAME
        if self.path.exists():
            shutil.copyfile(self.path, copy)
        else:
            copy.touch()
        return copy

    def take_back(self, copy: Path, lent_at: float) -> int:
        """Add what the build learned since `lent_at` (seconds). Returns how many lines were kept."""
        new = [line for line in copy.read_text(errors="replace").splitlines()[-MOST_LINES:] if self._is_fact(line, lent_at)]
        if new:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as f:
                f.writelines(line + "\n" for line in new)
        return len(new)

    def _is_fact(self, line: str, lent_at: float) -> bool:
        try:
            fact = json.loads(line)
        except ValueError:
            return False
        if not isinstance(fact, dict) or fact.get("model") not in self.models or fact.get("why", WHY[0]) not in WHY:
            return False
        if not fact.keys() <= {"model", "why", *NUMBERS} or not all(_is_number(fact[k]) for k in NUMBERS if k in fact):
            return False
        # Lines from before the loan are ours already; the date also keeps out a rest that never ends.
        return lent_at * 1000 <= fact.get("at", 0) <= time.time() * 1000 and json.dumps(fact, separators=(",", ":")) == line


def _is_number(x: object) -> bool:
    return isinstance(x, int | float) and not isinstance(x, bool) and math.isfinite(x) and x >= 0
