"""What a scenario is made of. Halden Trail is one; a rehearsal with an invented client would be another."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta

from .desk import HelpTicket, Seed, ShopOrder


@dataclass(frozen=True)
class Person:
    """Answers what they are asked, and nothing else. `knows` pairs the words that bring up a topic with what is said."""

    persona_id: str
    name: str
    role: str
    knows: tuple[tuple[str, str], ...]

    def answer(self, question: str) -> str:
        words = question.lower()
        said = [answer for topic, answer in self.knows if re.search(topic, words)]
        return " ".join(said) if said else "I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague."


@dataclass(frozen=True)
class Expected:
    """The right end state for a ticket. Written by hand from the policy, never computed by the code being judged."""

    status: tuple[str, ...]
    rules: tuple[str, ...]
    refund: tuple[str, ...] = ("0",)  # more than one only where the brief allows two readings
    credit: str = "0"
    approval: str | None = None
    replacement: bool = False
    exchange: bool = False
    free_label: bool = False
    offer: str | None = None  # an amount the reply must name
    routine: bool = True  # can be closed without a person


@dataclass(frozen=True)
class Case:
    at: float  # minutes into the shift
    ticket: HelpTicket
    order_id: str | None
    expected: Expected
    meaning: dict[str, object]  # what a careful person would read in the message
    decision: str = "approved"
    decision_after: float = 40
    decision_arrives_twice: bool = False


@dataclass(frozen=True)
class Change:
    at: float
    request_text: str


@dataclass(frozen=True)
class Scenario:
    name: str
    client_name: str
    request_text: str
    people: tuple[Person, ...]
    starts_at: datetime
    orders: tuple[ShopOrder, ...]
    cases: tuple[Case, ...]
    returns_days_ago: dict[str, list[int]]
    practice: Seed
    deadline_s: float
    day_minutes: float = 480
    change: Change | None = None
    outage: tuple[float, float] | None = None
    sent_again: tuple[str, ...] = ()
    description: str = ""

    def virtual(self, at: float) -> datetime:
        """The shift is made of working days. Minute 480 is the second morning, not the first evening."""
        day, minute = divmod(max(at, 0), self.day_minutes)
        return self.starts_at + timedelta(days=day, minutes=minute)
