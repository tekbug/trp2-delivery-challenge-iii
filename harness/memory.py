import json
import math
import shutil
import time
from pathlib import Path

NAME = "models.jsonl"
WHY = ("missing", "busy", "slow", "broken")
NUMBERS = ("at", "s", "could", "cached", "share")
MOST_LINES = 2_000


class ModelMemory:
    def __init__(self, path: Path, models: list[str]):
        self.path = path
        self.models = frozenset(models)

    def lend(self, folder: Path) -> Path:
        copy = folder / NAME
        if self.path.exists():
            shutil.copyfile(self.path, copy)
        else:
            copy.touch()
        return copy

    def take_back(self, copy: Path, lent_at_s: float) -> int:
        new = [line for line in copy.read_text(errors="replace").splitlines()[-MOST_LINES:] if self._is_fact(line, lent_at_s)]
        if new:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as f:
                f.writelines(line + "\n" for line in new)
        return len(new)

    def _is_fact(self, line: str, lent_at_s: float) -> bool:
        try:
            fact = json.loads(line)
        except ValueError:
            return False
        if not isinstance(fact, dict) or fact.get("model") not in self.models or fact.get("why", WHY[0]) not in WHY:
            return False
        if not fact.keys() <= {"model", "why", *NUMBERS} or not all(_is_number(fact[k]) for k in NUMBERS if k in fact):
            return False
        return lent_at_s * 1000 <= fact.get("at", 0) <= time.time() * 1000 and json.dumps(fact, separators=(",", ":")) == line


def _is_number(x: object) -> bool:
    return isinstance(x, int | float) and not isinstance(x, bool) and math.isfinite(x) and x >= 0
