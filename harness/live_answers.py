"""What the client's services answered the live app, read from the steps that `base` writes (`world.answered`, `world.refused`).

The harness learns from it while the app is live, and only for the order it serves: no answer is kept for another run or another client.
"""

import json
from pathlib import Path
from typing import Any

from .practice import Sample


def given_to_the_app(product_dir: Path) -> list[Sample]:
    found: dict[str, Sample] = {}
    for trace in sorted(product_dir.glob("steps-v*.jsonl")) if product_dir.is_dir() else ():
        for line in trace.read_text(encoding="utf-8").splitlines():
            try:
                step = json.loads(line)
            except json.JSONDecodeError:  # the line that the app is writing now
                continue
            detail: dict[str, Any] = step.get("detail") or {}
            if step.get("step") == "world.answered":
                sample = Sample(tool=detail["tool"], args=detail.get("args") or {}, output=detail.get("output"))
            elif step.get("step") == "world.refused":
                sample = Sample(tool=detail["tool"], args=detail.get("args") or {}, error=detail.get("error") or "refused")
            else:
                continue
            found.setdefault(_same(sample), sample)
    return list(found.values())


def with_what_the_app_heard(samples: list[Sample], product_dir: Path) -> list[Sample]:
    have = {_same(s) for s in samples}
    return [*samples, *(s for s in given_to_the_app(product_dir) if _same(s) not in have)]


def _same(sample: Sample) -> str:
    return json.dumps([sample.tool, sample.args, sample.output, sample.error], sort_keys=True, default=str)
