import json
import re
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, ConfigDict

REQUEST = 0
A_JOB = re.compile(r"\bschedule\.[a-z_]*[a-z]")
PAGE = "page"
NO_REASON = "No reason was given."
LEAST_FOR_A_NUMBERING = 3

Kind = Literal["does", "rule", "approval", "hand_over", "message", "system", "success"]
HEADINGS: dict[Kind, str] = {"does": "What the app does", "rule": "Rules", "approval": "What needs a person's approval",
                             "hand_over": "What goes to a person", "message": "How the app writes", "system": "Systems and events",
                             "success": "How success is measured"}


@dataclass(frozen=True)
class Answered:
    number: int
    persona_id: str
    question: str
    why: str
    answer: str
    refused: bool = False
    subject: str = ""

    @property
    def is_page(self) -> bool:
        return self.subject == PAGE


class Said(BaseModel):
    ref: str
    who: str
    asked: str
    words: str


class Statement(BaseModel):
    id: str
    kind: Kind
    name: str
    text: str
    said: list[Said]
    why: str
    confirm_with: str = ""
    confirm_question: str = ""
    numbers_nobody_said: list[str] = []

    @property
    def is_default(self) -> bool:
        return not self.said


class Service(BaseModel):
    name: str
    what: str


class CaseEnd(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case: str
    first: str
    if_not_possible: str
    ends: str
    said_in: list[str]
    ask: str


class Changed(BaseModel):
    id: str
    before: str
    now: str


class Mold(BaseModel):
    product_id: str
    client_name: str
    version: int
    order_id: str
    purpose: str
    statements: list[Statement]
    services: list[Service]
    unused: list[Said]
    names_never_explained: list[str] = []
    cases: list[CaseEnd] = []
    change_request: str = ""
    changed: list[Changed] = []

    def as_json(self) -> str:
        body = self.model_dump()
        for line, statement in zip(body["statements"], self.statements):
            line["default"] = statement.is_default
        return json.dumps(body, indent=2, ensure_ascii=False) + "\n"

    def as_markdown(self, quotes: bool = True) -> str:
        defaults = [s for s in self.statements if s.is_default]
        lines = [f"# {self.client_name}: the mold, version {self.version}", "", self.purpose, "",
                 f"{len(self.statements)} statements: {len(self.statements) - len(defaults)} said by the client, {len(defaults)} our own defaults.", ""]
        for kind, heading in HEADINGS.items():
            if not (found := [s for s in self.statements if s.kind == kind]):
                continue
            lines += [f"## {heading}", ""]
            for s in found:
                lines.append(f"- **{s.id}{f' ({s.name})' if s.name else ''}** {s.text}")
                lines += [f"  - {w.who}, {f'answer {w.ref}' if w.asked else 'in the request' if w.ref.startswith(f'{REQUEST}.') else 'in a later change'}: “{w.words}”" for w in s.said if quotes]
                if s.is_default:
                    lines.append("  - **Our default. Nobody said this.**")
                if s.why:
                    lines.append(f"  - Why: {s.why}")
                if s.numbers_nobody_said:
                    lines.append(f"  - Not in those words: {', '.join(s.numbers_nobody_said)}")
            lines.append("")
        if self.cases:
            lines += ["## Every case, to its end", "", "The statements above, worked out for each case that they name.", ""]
            lines += [f"- **{c.case}** First: {c.first}{f' If that is not possible: {c.if_not_possible}' if c.if_not_possible else ''} It ends: {c.ends}{'' if c.said_in else ' **Our default: nobody said what happens first.**'}"
                      for c in self.cases] + [""]
        lines += ["## Services the app may use", "", *(f"- `{s.name}`: {s.what}" for s in self.services), ""]
        if self.names_never_explained:
            lines += ["## Rules nobody explained", "", f"Going by the client's own numbering, we never heard: {', '.join(self.names_never_explained)}.", ""]
        if self.unused:
            lines += ["## Said, but used by no statement", "", *(f"- {w.ref} {w.who}: “{w.words}”" for w in self.unused), ""]
        return "\n".join(lines)


class DraftStatement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Kind
    name: str
    text: str
    said_in: list[str]
    why: str
    confirm_with: str
    confirm_question: str


class Draft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    purpose: str
    cases: list[CaseEnd]
    statements: list[DraftStatement]


class Correction(DraftStatement):
    replaces: str


class Corrections(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cases: list[CaseEnd]
    statements: list[Correction]


@dataclass
class Conversation:
    client_name: str
    request: str
    people: dict[str, str]
    answered: list[Answered] = field(default_factory=list)
    first: int = REQUEST

    def who(self, persona_id: str) -> str:
        return self.people.get(persona_id, persona_id)

    def said(self) -> dict[str, Said]:
        found = {f"{self.first}.{i}": Said(ref=f"{self.first}.{i}", who=self.client_name, asked="", words=words)
                 for i, words in enumerate(sentences(self.request), 1)}
        first: dict[tuple[str, str], Said] = {}
        for a in self.answered:
            for i, words in enumerate(sentences(a.answer) if not a.refused else [], 1):
                said = Said(ref=f"{a.number}.{i}", who=self.who(a.persona_id), asked=a.question, words=words)
                found[said.ref] = first.setdefault((a.persona_id, words), said)
        return found

    def jobs_told(self) -> list[str]:
        return list(dict.fromkeys(job for a in self.answered if not a.refused for job in A_JOB.findall(a.answer)))

    def rules_told(self) -> dict[str, dict[int, str]]:
        told: dict[str, dict[int, str]] = {}
        for a in self.answered:
            for letter, number in re.findall(r"\b([A-Z])(\d{1,2})\b(?=[:.)]? )", a.answer if not a.refused else ""):
                told.setdefault(letter, {}).setdefault(int(number), a.persona_id)
        return {letter: numbers for letter, numbers in told.items() if len(numbers) >= LEAST_FOR_A_NUMBERING}

    def script(self, after: int = -1) -> str:
        said = self.said()

        def spoken(number: int) -> list[str]:
            here = {ref: s for ref, s in said.items() if ref.startswith(f"{number}.")}
            again = [s.ref for ref, s in here.items() if s.ref != ref]
            return [f"{ref} {s.words}" for ref, s in here.items() if s.ref == ref] + ([f"(says again: {', '.join(again)})"] if again else [])

        parts = ["\n".join(["The request:", *spoken(self.first)])] if after < self.first else []
        for a in self.answered:
            if a.number > after:
                head = (f"{a.number}. A page that the client keeps: {a.persona_id}" if a.is_page else
                        f"Question {a.number}, to {self.who(a.persona_id)} ({a.persona_id}): {a.question}")
                parts.append("\n".join([head, *([f"Not answered: {a.answer}"] if a.refused else spoken(a.number))]))
        return "\n\n".join(parts)

    def as_markdown(self) -> str:
        lines = [f"# What {self.client_name}'s people told us", "", "The request:", "", f"> {self.request}", ""]
        for a in self.answered:
            lines += [f"## {a.number}. {'Page' if a.is_page else 'To'} {self.who(a.persona_id)}", "", a.question, "", f"*Why we asked: {a.why}*", "",
                      *([f"Not answered: {a.answer}"] if a.refused else [f"> {line}" for line in a.answer.splitlines() if line.strip()]), ""]
        return "\n".join(lines)


def names_never_explained(rules_told: dict[str, dict[int, str]]) -> list[str]:
    return [f"{letter}{n}" for letter, told in rules_told.items() for n in range(1, max(told)) if n not in told]


def names_after_the_last(rules_told: dict[str, dict[int, str]]) -> list[str]:
    return [f"{letter}{max(told) + 1}" for letter, told in rules_told.items()]


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[^a-z])|\n+", text) if re.search(r"\w", s)]


def numbers(text: str) -> set[str]:
    found = re.findall(r"(?<![A-Za-z0-9])\d[\d,]*(?:\.\d+)?", text)
    return {f"{float(n.replace(',', '')):g}" for n in found}


def grounded(draft: DraftStatement, statement_id: str, said: dict[str, Said]) -> Statement:
    cited = list({said[ref].ref: said[ref] for ref in draft.said_in if ref in said}.values())
    spoken = " ".join(f"{s.asked} {s.words}" for s in cited)
    why = draft.why
    if not cited and draft.said_in:
        why = f"{why} It was said to rest on {', '.join(draft.said_in)}, but nobody said that.".strip()
    elif not cited and not why.strip():
        why = NO_REASON
    return Statement(id=statement_id, kind=draft.kind, name=draft.name, text=draft.text, said=cited, why=why,
                     confirm_with=draft.confirm_with if not cited else "", confirm_question=draft.confirm_question if not cited else "",
                     numbers_nobody_said=sorted(numbers(draft.text) - numbers(spoken), key=float) if cited else [])


def unknown_refs(draft: DraftStatement, said: dict[str, Said]) -> list[str]:
    return [ref for ref in draft.said_in if ref not in said]


def unused(said: dict[str, Said], statements: list[Statement]) -> list[Said]:
    used = {w.words.casefold() for s in statements for w in s.said}
    left: dict[str, Said] = {}
    for s in said.values():
        if s.words.casefold() not in used:
            left.setdefault(s.words.casefold(), s)
    return list(left.values())
