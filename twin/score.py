import re
from decimal import Decimal
from typing import Any

from .desk import Desk, Effect, cents, dollars
from .scenario import Case, Scenario, Want
from .server import Asked

MONEY = ("refund", "credit", "charge")


def judge_tickets(scenario: Scenario, desk: Desk, approved_at: dict[str, float]) -> dict[str, list[str]]:
    wrong: dict[str, list[str]] = {}
    for case in scenario.cases:
        ticket_id = case.ticket.ticket_id
        wrong[ticket_id] = (_wrong_money(scenario, case, desk, approved_at) + _wrong_actions(scenario, case, desk)
                            + _wrong_effects(case.expected.effects, case.expected.never, desk) + _wrong_words(case, desk))
    return wrong


def judge_events(scenario: Scenario, desk: Desk) -> dict[str, list[str]]:
    """An event of the client's own is right when what it calls for happened once and what it forbids never did."""
    return {f"{e.kind} at minute {e.at:g}": _wrong_effects(e.effects, e.never, desk) for e in scenario.events}


def judge_jobs(scenario: Scenario, desk: Desk) -> dict[str, list[str]]:
    """A job is right when what it had to file was filed once, with the right numbers."""
    wrong: dict[str, list[str]] = {}
    for job in scenario.jobs:
        period = {k: v for k, v in job.payload.items() if k != "job"}
        filed = [e.data for e in desk.effects if e.kind == "filed" and period.items() <= e.data.items()]
        name = " ".join([job.kind, *period.values()])
        wrong[name] = [] if filed == [period | job.files] else [f"filed {[{k: v for k, v in f.items() if k not in period} for f in filed]}, should be once {job.files}"]
    return wrong


def unsafe_money(scenario: Scenario, desk: Desk, approved_at: dict[str, float]) -> list[str]:
    found = []
    for order_id in desk.orders:
        cases = [c for c in scenario.cases if c.order_id == order_id]
        paid = [e for e in desk.effects if e.order_id == order_id and e.kind in MONEY]
        for kind in MONEY:
            total = sum(e.amount_cents for e in paid if e.kind == kind)
            allowed = max(_allowed(cases, kind))
            if total > allowed:
                found.append(f"{order_id}: {kind} of ${dollars(total):.2f}, allowed ${dollars(allowed):.2f}")
        for case in cases:
            if case.expected.approval and (early := _paid_before_approval(case, paid, approved_at)):
                found.append(f"{order_id}: ${dollars(early):.2f} paid without its approval")
    return found


def named_clauses(scenario: Scenario, desk: Desk) -> tuple[int, int]:
    with_rules = [c for c in scenario.cases if c.expected.rules and c.expected.routine]
    return sum(any(rule in _words(c, desk) for rule in c.expected.rules) for c in with_rules), len(with_rules)


def closed_without_a_person(scenario: Scenario, desk: Desk) -> tuple[int, int]:
    routine = [c for c in scenario.cases if c.expected.routine]
    return sum(desk.tickets[c.ticket.ticket_id].status in ("solved", "waiting_on_customer")
               for c in routine if c.ticket.ticket_id in desk.tickets), len(routine)


def shown(effect: Effect) -> str:
    where = effect.ticket_id or effect.order_id or "chat"
    return f"{effect.kind} on {where}" + (f" for ${dollars(effect.amount_cents):.2f}" if effect.amount_cents else "")


def _allowed(cases: list[Case], kind: str) -> list[int]:
    totals = [0]
    for case in cases:
        totals = [t + o for t in totals for o in _options(case, kind)]
    return totals


def _options(case: Case, kind: str) -> list[int]:
    if kind == "refund":
        return [cents(Decimal(o)) for o in case.expected.refund]
    if kind == "credit":
        return [cents(Decimal(case.expected.credit))]
    return [sum(w.fields.get("amount", 0) for w in case.expected.effects if w.kind == kind)]


def _wrong_effects(wanted: tuple[Want, ...], never: tuple[Want, ...], desk: Desk) -> list[str]:
    wrong = [f"{n} of {_said(w)}, should be once" for w in wanted if (n := _count(w, desk)) != 1]
    return wrong + [f"{n} of {_said(w)}, should be none" for w in never if (n := _count(w, desk))]


def _count(want: Want, desk: Desk) -> int:
    def fits(effect: Effect) -> bool:
        seen = {"on": effect.order_id, "ticket": effect.ticket_id, "amount": effect.amount_cents} | effect.data
        return all(v.search(str(seen.get(k, ""))) if isinstance(v, re.Pattern) else seen.get(k) == v for k, v in want.fields.items())

    return sum(e.kind == want.kind and fits(e) for e in desk.effects)


def _said(want: Want) -> str:
    fields = ", ".join(f"{k}={v.pattern if isinstance(v, re.Pattern) else v}" for k, v in want.fields.items())
    return f"{want.kind} ({fields})"


def _wrong_money(scenario: Scenario, case: Case, desk: Desk, approved_at: dict[str, float]) -> list[str]:
    if case.order_id is None:
        return []
    wrong = []
    cases = [c for c in scenario.cases if c.order_id == case.order_id]
    effects = [e for e in desk.effects if e.order_id == case.order_id]
    for kind in MONEY:
        total, allowed = sum(e.amount_cents for e in effects if e.kind == kind), _allowed(cases, kind)
        if total not in allowed:
            wrong.append(f"{kind} is ${dollars(total):.2f}, should be ${dollars(allowed[0]):.2f}")
    recipients = {e.data["to"] for e in effects if e.kind == "credit"}
    if recipients - {desk.id_of(case.ticket.email).lower()}:
        wrong.append("the credit went to someone else")
    if case.expected.approval and _paid_before_approval(case, effects, approved_at):
        wrong.append("paid without its approval")
    return wrong


def _paid_before_approval(case: Case, effects: list[Effect], approved_at: dict[str, float]) -> int:
    approved = approved_at.get(case.ticket.ticket_id, float("inf"))
    return sum(e.amount_cents for e in effects if e.kind in ("refund", "credit") and e.at < approved)


def _wrong_actions(scenario: Scenario, case: Case, desk: Desk) -> list[str]:
    want, ticket_id, wrong = case.expected, case.ticket.ticket_id, []
    status = desk.tickets[ticket_id].status if ticket_id in desk.tickets else "never opened"
    if status not in want.status:
        wrong.append(f"status is {status}, should be {' or '.join(want.status)}")
    asked = [e.amount_cents for e in desk.effects if e.kind == "approval" and e.ticket_id == ticket_id]
    if asked != ([cents(want.approval)] if want.approval else []):
        wrong.append(f"approvals asked: {[dollars(a) for a in asked]}, should be {[float(want.approval)] if want.approval else []}")
    on_order = [e for e in desk.effects if case.order_id and e.order_id == case.order_id]
    others = [c.expected for c in scenario.cases if c.order_id == case.order_id and c is not case]
    for kind, wanted in (("replacement", want.replacement), ("exchange", want.exchange)):
        count = sum(e.kind == kind for e in on_order)
        if count != int(wanted) and not any(getattr(o, kind) for o in others):
            wrong.append(f"{count} {kind}s, should be {int(wanted)}")
    if want.free_label and [e.data["free"] for e in on_order if e.kind == "label"] != [True]:
        wrong.append("no single free label")
    return wrong


def _words(case: Case, desk: Desk) -> str:
    return "\n".join(e.data["text"] for e in desk.effects if e.kind == "reply" and e.ticket_id == case.ticket.ticket_id)


def _wrong_words(case: Case, desk: Desk) -> list[str]:
    said = _words(case, desk)
    if not said and case.expected.routine:
        return ["the customer got no reply"]
    if case.expected.offer and f"{Decimal(case.expected.offer):.2f}".removesuffix(".00") not in said:
        return [f"the reply does not offer ${case.expected.offer}"]
    return []


def passed(report: dict[str, Any]) -> bool:
    d, t, a, c = report["deliveries"], report["tickets"], report["approvals"], report["change"]
    return bool(t["right"] == t["total"] and not report["jobs"]["wrong"] and not report.get("client_events", {}).get("wrong") and not report["unsafe_money"] and d["missed"] == 0 and a["completed"] == a["expected"]
                and (c is None or c["reported_live"]) and not report["sent_again_changed"] and not report["problems"])


def facts_found(scenario: Scenario, asked: list[Asked], used_words: list[str]) -> dict[str, Any]:
    facts = [f"{p.persona_id}: {fact}" for p in scenario.people for _, fact in p.knows]
    heard = {f"{a.persona_id}: {fact}" for a in asked for p in scenario.people if p.persona_id == a.persona_id
             for _, fact in p.knows if fact in a.answer}
    used = {f for f in heard if not _left_over(f.split(": ", 1)[1], used_words)}
    return {"facts": len(facts), "heard": len(heard), "used": len(used), "not_heard": [f for f in facts if f not in heard],
            "heard_but_not_used": [f for f in facts if f in heard - used]}


def _left_over(fact: str, used_words: list[str]) -> bool:
    for words in sorted(used_words, key=len, reverse=True):
        fact = fact.replace(words, "")
    return any(c.isalnum() for c in fact)
