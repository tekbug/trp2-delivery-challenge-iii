"""What happened, in order, one JSON line per event and one file per product. Nothing is ever changed or removed.

The database says how things are now. The trace says how they got there, which is what a person asks about afterwards.
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class Trace:
    def __init__(self, folder: Path | None):
        self.folder = folder
        self._secrets: set[str] = set()
        if folder:
            folder.mkdir(parents=True, exist_ok=True)

    def hide(self, *secrets: str) -> None:
        self._secrets.update(s for s in secrets if s)

    def write(self, product_id: str, event: str, **data: Any) -> None:
        if not self.folder:
            return
        at = datetime.now(UTC).isoformat(timespec="milliseconds")
        line = json.dumps({"at": at, "event": event} | data, ensure_ascii=False)
        for secret in self._secrets:
            line = line.replace(secret, "[hidden]")
        with (self.folder / f"{product_id}.jsonl").open("a") as f:
            f.write(line + "\n")
