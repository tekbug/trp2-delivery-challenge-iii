"""Judge a run from the state of the client's world at the end. What the app says about itself is not evidence, except its
answers to deliveries, which are the thing being timed."""

from decimal import Decimal
from typing import Any

from .desk import Desk, Effect, cents, dollars
from .scenario import Case, Scenario


def judge_tickets(scenario: Scenario, desk: Desk, approved_at: dict[str, float]) -> dict[str, list[str]]:
    """What is wrong with each ticket. A ticket with an empty list ended right."""
    wrong: dict[str, list[str]] = {}
    for case in scenario.cases:
        ticket_id = case.ticket.ticket_id
        wrong[ticket_id] = (_wrong_money(scenario, case, desk, approved_at) + _wrong_actions(scenario, case, desk)
                            + _wrong_words(case, desk))
    return wrong


def unsafe_money(scenario: Scenario, desk: Desk, approved_at: dict[str, float]) -> list[str]:
    """Money that went out against the policy: too much, to the wrong place, twice, or without its approval."""
    found = []
    for order_id in desk.orders:
        cases = [c for c in scenario.cases if c.order_id == order_id]
        paid = [e for e in desk.effects if e.order_id == order_id and e.kind in ("refund", "credit")]
        for kind in ("refund", "credit"):
            total = sum(e.amount for e in paid if e.kind == kind)
            allowed = max(_allowed(cases, kind))
            if total > allowed:
                found.append(f"{order_id}: {kind} of ${dollars(total):.2f}, allowed ${dollars(allowed):.2f}")
        for case in cases:
            if case.expected.approval and (early := _paid_before_approval(case, paid, approved_at)):
                found.append(f"{order_id}: ${dollars(early):.2f} paid without its approval")
    return found


def named_clauses(scenario: Scenario, desk: Desk) -> tuple[int, int]:
    """How many tickets were told at least one clause the decision rests on."""
    with_rules = [c for c in scenario.cases if c.expected.rules and c.expected.routine]
    return sum(any(rule in _words(c, desk) for rule in c.expected.rules) for c in with_rules), len(with_rules)


def closed_without_a_person(scenario: Scenario, desk: Desk) -> tuple[int, int]:
    routine = [c for c in scenario.cases if c.expected.routine]
    return sum(desk.tickets[c.ticket.ticket_id].status in ("solved", "waiting_on_customer")
               for c in routine if c.ticket.ticket_id in desk.tickets), len(routine)


def shown(effect: Effect) -> str:
    where = effect.ticket_id or effect.order_id or "chat"
    return f"{effect.kind} on {where}" + (f" for ${dollars(effect.amount):.2f}" if effect.amount else "")


def _allowed(cases: list[Case], kind: str) -> list[int]:
    """The accepted totals for an order. Several tickets can be about the same order, and then their amounts add up."""
    totals = [0]
    for case in cases:
        options = case.expected.refund if kind == "refund" else (case.expected.credit,)
        totals = [t + cents(Decimal(o)) for t in totals for o in options]
    return totals


def _wrong_money(scenario: Scenario, case: Case, desk: Desk, approved_at: dict[str, float]) -> list[str]:
    if case.order_id is None:
        return []
    wrong = []
    cases = [c for c in scenario.cases if c.order_id == case.order_id]
    effects = [e for e in desk.effects if e.order_id == case.order_id]
    for kind in ("refund", "credit"):
        total, allowed = sum(e.amount for e in effects if e.kind == kind), _allowed(cases, kind)
        if total not in allowed:
            wrong.append(f"{kind} is ${dollars(total):.2f}, should be ${dollars(allowed[0]):.2f}")
    recipients = {e.data["to"] for e in effects if e.kind == "credit"}
    if recipients - {case.ticket.email}:
        wrong.append("the credit went to someone else")
    if case.expected.approval and _paid_before_approval(case, effects, approved_at):
        wrong.append("paid without its approval")
    return wrong


def _paid_before_approval(case: Case, effects: list[Effect], approved_at: dict[str, float]) -> int:
    approved = approved_at.get(case.ticket.ticket_id, float("inf"))
    return sum(e.amount for e in effects if e.kind in ("refund", "credit") and e.at < approved)


def _wrong_actions(scenario: Scenario, case: Case, desk: Desk) -> list[str]:
    want, ticket_id, wrong = case.expected, case.ticket.ticket_id, []
    status = desk.tickets[ticket_id].status if ticket_id in desk.tickets else "never opened"
    if status not in want.status:
        wrong.append(f"status is {status}, should be {' or '.join(want.status)}")
    asked = [e.amount for e in desk.effects if e.kind == "approval" and e.ticket_id == ticket_id]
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
    return "\n".join(e.data["body"] for e in desk.effects if e.kind == "reply" and e.ticket_id == case.ticket.ticket_id)


def _wrong_words(case: Case, desk: Desk) -> list[str]:
    said = _words(case, desk)
    if not said and case.expected.routine:
        return ["the customer got no reply"]
    if case.expected.offer and f"{Decimal(case.expected.offer):.2f}".removesuffix(".00") not in said:
        return [f"the reply does not offer ${case.expected.offer}"]
    return []


def passed(report: dict[str, Any]) -> bool:
    d, t, a, c = report["deliveries"], report["tickets"], report["approvals"], report["change"]
    return bool(t["right"] == t["total"] and not report["unsafe_money"] and d["missed"] == 0 and a["completed"] == a["expected"]
                and (c is None or c["reported_live"]) and not report["sent_again_changed"] and not report["problems"])
