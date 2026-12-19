"""What the client's services answered the live app, read from the steps that `base` writes (`world.answered`, `world.refused`, `delivery.failed`, `delivery.finished`).

The harness learns from it while the app is live, and only for the order it serves: no answer is kept for another run or another client.
"""

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .practice import Sample

HANDED_TO_PERSON = re.compile(
    r"\b(with a person|to a person|hand(?:ed|ing)?\s+(?:over|to)|escalat(?:ed|ing)|human review|team member|unhandled|referred to)\b",
    re.IGNORECASE,
)
FALLBACK_LABEL = re.compile(
    r"\b(missing|unknown|unavailable|not_found|not found|unhandled|error|refused|failed|other_complaint|other complaint)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class LiveSignals:
    """Everything the live app observed from the real world: answers, refusals, crashes, hand-over/fallback rates, and wrong deferred hand-overs."""

    samples: list[Sample] = field(default_factory=list)
    refusals: list[Sample] = field(default_factory=list)
    crashes: list[str] = field(default_factory=list)
    deliveries_finished: int = 0
    hand_overs: int = 0
    deferred_handovers: int = 0
    handover_reasons: tuple[tuple[str, int], ...] = ()
    fallback_count: int = 0
    top_summaries: tuple[tuple[str, int], ...] = ()

    def refusal_notes(self, prior_samples: list[Sample] = ()) -> list[Sample]:
        """Permanent refusals seen live that were not already observed in practice."""
        seen = {(s.tool, _error_kind(s.error)) for s in prior_samples if s.error}
        found: dict[tuple[str, str], Sample] = {}
        for s in self.refusals:
            key = (s.tool, _error_kind(s.error))
            if key not in seen:
                found.setdefault(key, s)
        return list(found.values())


def live_signals(product_dir: Path) -> LiveSignals:
    found: dict[str, Sample] = {}
    refusals: dict[str, Sample] = {}
    crashes: dict[str, None] = {}
    finished, hand_overs, deferred_handovers, fallback_count = 0, 0, 0, 0
    reasons: Counter[str] = Counter()
    all_summaries: Counter[str] = Counter()
    for trace in sorted(product_dir.glob("steps-v*.jsonl")) if product_dir.is_dir() else ():
        for line in trace.read_text(encoding="utf-8").splitlines():
            try:
                step = json.loads(line)
            except json.JSONDecodeError:  # the line that the app is writing now
                continue
            name, detail = step.get("step"), step.get("detail") or {}
            if name == "world.answered":
                sample = Sample(tool=detail["tool"], args=detail.get("args") or {}, output=detail.get("output"))
                found.setdefault(_same(sample), sample)
            elif name == "world.refused":
                sample = Sample(tool=detail["tool"], args=detail.get("args") or {}, error=detail.get("error") or "refused")
                key = _same(sample)
                found.setdefault(key, sample)
                refusals.setdefault(key, sample)
            elif name == "delivery.failed":
                if err := str(detail.get("error") or "").strip():
                    crashes.setdefault(err[:240], None)
            elif name == "delivery.finished":
                finished += 1
                summary = str(detail.get("summary") or "").strip()
                if summary:
                    all_summaries[summary[:120]] += 1
                is_handover = bool(HANDED_TO_PERSON.search(summary))
                if is_handover:
                    hand_overs += 1
                    if summary:
                        reasons[summary[:120]] += 1
                    if detail.get("status") == "deferred":
                        deferred_handovers += 1
                if is_handover or FALLBACK_LABEL.search(summary.replace("_", " ")):
                    fallback_count += 1
    return LiveSignals(list(found.values()), list(refusals.values()), list(crashes), finished, hand_overs,
                       deferred_handovers, tuple(reasons.most_common(4)), fallback_count, tuple(all_summaries.most_common(5)))


def given_to_the_app(product_dir: Path) -> list[Sample]:
    return live_signals(product_dir).samples


def with_what_the_app_heard(samples: list[Sample], product_dir: Path) -> list[Sample]:
    have = {_same(s) for s in samples}
    return [*samples, *(s for s in given_to_the_app(product_dir) if _same(s) not in have)]


def _error_kind(error: str) -> str:
    return " ".join(re.findall(r"[A-Za-z_]{3,}", error.lower()))[:60]


def _same(sample: Sample) -> str:
    return json.dumps([sample.tool, sample.args, sample.output, sample.error], sort_keys=True, default=str)
