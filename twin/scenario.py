import re
from dataclasses import dataclass
from datetime import datetime, timedelta

from .desk import Desk, HelpTicket, Seed, ShopOrder


@dataclass(frozen=True)
class Person:
    persona_id: str
    name: str
    role: str
    knows: tuple[tuple[str, str], ...]

    def answer(self, question: str) -> str:
        words = question.lower()
        said = [answer for topic, answer in self.knows if re.search(topic, words) or _named(answer, question)]
        return " ".join(said) if said else "I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague."


def _named(answer: str, question: str) -> bool:
    label = re.match(r"[A-Z]\d+(?=:)", answer)
    return bool(label and re.search(rf"\b{label[0]}\b", question))


@dataclass(frozen=True)
class Expected:
    status: tuple[str, ...]
    rules: tuple[str, ...]
    refund: tuple[str, ...] = ("0",)
    credit: str = "0"
    approval: str | None = None
    replacement: bool = False
    exchange: bool = False
    free_label: bool = False
    offer: str | None = None
    routine: bool = True


@dataclass(frozen=True)
class Case:
    at: float
    ticket: HelpTicket
    order_id: str | None
    expected: Expected
    meaning: dict[str, object]
    decision: str = "approved"
    decision_after: float = 40
    decision_arrives_twice: bool = False
    decision_comes_early: bool = False


@dataclass(frozen=True)
class Job:
    """Work that no customer asked for. It comes a second time under another request id."""
    at: float
    kind: str
    payload: dict[str, str]
    files: dict[str, object]
    again_at: float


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
    desk: type[Desk] = Desk
    jobs: tuple[Job, ...] = ()

    def virtual(self, at: float) -> datetime:
        day, minute = divmod(max(at, 0), self.day_minutes)
        return self.starts_at + timedelta(days=day, minutes=minute)
