"""The client's services. Their names and inputs follow the factory contract's help page. What they answer and how they refuse follows
the real run in real.json, and a test compares the two."""

import copy
import re
import time
import zlib
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Any

from pydantic import Field

STATUSES = ("open", "waiting_on_customer", "with_person", "solved")
CHANNELS = ("refund-approvals", "refunds", "support")
APPROVALS_CHANNEL = CHANNELS[0]
SHIPPING = "SHIP"


class Refused(Exception):
    def __init__(self, error: str, **more: Any):
        super().__init__(error)
        self.answer = {"error": error} | more


def cents(amount: float | str | Decimal) -> int:
    exact = Decimal(str(amount)) * 100
    if exact != exact.to_integral_value():
        raise ValueError(f"an amount has at most two decimals: {amount}")
    return int(exact)


def dollars(amount: int) -> float:
    return float(Decimal(amount) / 100)


def sku_of(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def customer_id(email: str) -> str:
    return f"cus_{zlib.crc32(email.strip().lower().encode()) % 100_000:05}"


@dataclass
class Line:
    line_id: str
    name: str
    price_cents: int
    final_sale: bool = False
    parts: dict[str, int] = field(default_factory=dict)
    refunded_cents: int = 0
    credited_cents: int = 0
    in_stock: bool = True


@dataclass
class ShopOrder:
    order_id: str
    email: str
    delivered: date
    lines: list[Line]
    gift: bool = False
    shipping_cents: int = 0
    shipping_refunded_cents: int = 0
    dispute: bool = False
    more: dict[str, Any] = field(default_factory=dict)


@dataclass
class HelpTicket:
    ticket_id: str
    email: str
    name: str
    subject: str
    body: str
    opened_at: datetime
    status: str = "open"


@dataclass(frozen=True)
class Page:
    page_id: str
    title: str
    text: str
    updated: str = "2026-11-01"


@dataclass(frozen=True)
class Effect:
    kind: str
    at: float
    ticket_id: str | None
    order_id: str | None
    amount_cents: int
    data: dict[str, Any]


@dataclass
class Seed:
    orders: list[ShopOrder]
    tickets: list[HelpTicket]
    returns_days_ago: dict[str, list[int]] = field(default_factory=dict)
    pages: tuple[Page, ...] = ()
    today: date = date(2026, 12, 14)


class Desk:
    TOOLS = ("helpdesk_get_ticket", "helpdesk_reply", "helpdesk_note", "helpdesk_set_status", "helpdesk_customer_returns",
             "payments_get_order", "payments_find_orders", "payments_refund", "payments_credit", "payments_exchange",
             "payments_replacement", "payments_label", "teamchat_request_approval", "teamchat_get_approval", "teamchat_post",
             "policy_list", "policy_read")
    CHANNELS = CHANNELS
    id_of = staticmethod(customer_id)

    def __init__(self, seed: Seed, *, fail_every: int = 0, is_down: Callable[[], bool] = lambda: False,
                 on_approval: Callable[[str, str | None], Awaitable[None] | None] = lambda approval_id, about: None,
                 on_refund: Callable[[dict[str, Any]], None] = lambda settled: None, answer_after: Callable[[], Awaitable[None]] | None = None):
        self.seed = seed
        self.fail_every = fail_every
        self.is_down = is_down
        self.on_approval = on_approval
        self.on_refund = on_refund
        self.answer_after = answer_after
        self.reset()

    def reset(self) -> None:
        self.orders = {o.order_id: copy.deepcopy(o) for o in self.seed.orders}
        self.tickets: dict[str, HelpTicket] = {}
        for ticket in self.seed.tickets:
            self.open_ticket(ticket)
        self.effects: list[Effect] = []
        self.approvals: dict[str, dict[str, Any]] = {}
        self.calls = 0
        self.help_desk_calls = 0
        self.unavailable = 0
        self._done: dict[str, tuple[Any, dict[str, Any]]] = {}

    def open_ticket(self, ticket: HelpTicket) -> None:
        self.tickets[ticket.ticket_id] = copy.deepcopy(ticket)

    def ticket_about(self, text: str) -> str | None:
        """Which ticket an approval request is about. The service takes only free text, so an app that names neither the ticket
        nor the order leaves the person who decides with nothing to go on."""
        named = [t for t in self.tickets if t in text.replace(",", " ").replace(":", " ").split()] or [t for t in self.tickets if t in text]
        if named:
            return max(named, key=len)
        orders = [o for o in self.orders if o in text]
        return next((t.ticket_id for t in self.tickets.values() if any(o in t.body for o in orders)
                     or (orders and t.email == self.orders[orders[0]].email)), None)

    async def helpdesk_get_ticket(self, ticket_id: str) -> dict[str, Any]:
        """One ticket by id."""
        self._help_desk()
        t = self._ticket(ticket_id)
        return {"ticket_id": t.ticket_id, "text": t.body, "replies": self._count("reply", ticket_id), "notes": self._count("note", ticket_id),
                "merged_into": "", "ticket": {"id": t.ticket_id, "customer": customer_id(t.email), "email": t.email, "order_id": self.order_named_in(t.body),
                                              "channel": "email", "text": t.body, "status": t.status, "created_at": t.opened_at.isoformat()}}

    async def helpdesk_reply(self, ticket_id: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Send the customer a reply on a ticket."""
        self._help_desk()
        self._ticket(ticket_id)
        return self._once(idempotency_key, "reply", {"text": text}, ticket_id=ticket_id, answer=lambda: {"reply_no": self._count("reply", ticket_id)})

    async def helpdesk_note(self, ticket_id: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Add an internal note to a ticket (the customer does not see it)."""
        self._help_desk()
        self._ticket(ticket_id)
        return self._once(idempotency_key, "note", {"text": text}, ticket_id=ticket_id, answer=lambda: {"note_no": self._count("note", ticket_id)})

    async def helpdesk_set_status(self, ticket_id: str, status: str, idempotency_key: str) -> dict[str, Any]:
        """Set a ticket's status (open, waiting_on_customer, with_person, solved)."""
        self._help_desk()
        ticket = self._ticket(ticket_id)
        if status not in STATUSES:
            raise Refused("status_unknown")

        def act() -> None:
            ticket.status = status

        return self._once(idempotency_key, "status", {"status": status}, act, ticket_id=ticket_id, answer=lambda: {"status": status})

    async def helpdesk_customer_returns(self, customer: str, days: Annotated[int, Field(ge=1, le=3650)]) -> dict[str, Any]:
        """A customer's returns in the last N days (by customer id)."""
        self._help_desk()
        ago = next((d for email, d in self.seed.returns_days_ago.items() if customer_id(email) == customer), [])
        recent = [{"order_id": f"HT-{900 + d}", "date": (self.seed.today - timedelta(days=d)).isoformat()} for d in ago if d <= days]
        return {"customer": customer, "days": days, "count": len(recent), "returns": recent}

    async def payments_get_order(self, order_id: str) -> dict[str, Any]:
        """One order with its lines (price paid, list price, final sale, kit parts, refunded, credited, remaining), shipping line,
        gift and open-dispute flags."""
        self.calls += 1
        return {"order": self._shown(self._order(order_id))}

    async def payments_find_orders(self, query: str) -> dict[str, Any]:
        """Ids of the orders of a customer id or an email address."""
        self.calls += 1
        wanted = query.strip().lower()
        return {"order_ids": [o.order_id for o in self.orders.values() if wanted in (o.email, customer_id(o.email))]}

    async def payments_refund(self, order_id: str, line_id: str, amount: int, reason: str, idempotency_key: str) -> dict[str, Any]:
        """Refund part or all of one order line to the original payment method. Amount in cents."""
        self.calls += 1
        order, line = self._line(order_id, line_id, or_shipping=True)

        def act() -> None:
            paid, refunded = (line.price_cents, line.refunded_cents) if line else (order.shipping_cents, order.shipping_refunded_cents)
            self._check_amount(amount)
            if amount > paid - refunded:
                raise Refused("exceeds_remaining", remaining=paid - refunded)
            if line:
                line.refunded_cents += amount
            else:
                order.shipping_refunded_cents += amount

        def answer() -> dict[str, Any]:
            refund_id = f"rf_{len(self.effects)}"
            self.on_refund({"refund_id": refund_id, "order_id": order_id, "amount": amount, "status": "settled"})
            left = line.price_cents - line.refunded_cents if line else order.shipping_cents - order.shipping_refunded_cents
            return {"refund_id": refund_id, "remaining": left, "status": "pending"}

        return self._once(idempotency_key, "refund", {"line_id": line_id, "reason": reason}, act, order_id=order_id,
                          amount_cents=amount, compare=(order_id, line_id, amount), answer=answer)

    async def payments_credit(self, order_id: str, line_id: str, customer: str, amount: int, reason: str,
                              idempotency_key: str) -> dict[str, Any]:
        """Give store credit for one order line to a customer (never cash). Amount in cents."""
        self.calls += 1
        _, line = self._line(order_id, line_id)

        def act() -> None:
            self._check_amount(amount)
            line.credited_cents += amount

        return self._once(idempotency_key, "credit", {"line_id": line_id, "to": customer.strip().lower(), "reason": reason}, act,
                          order_id=order_id, amount_cents=amount, compare=(order_id, line_id, customer, amount), answer=lambda: {"credit_id": f"cr_{len(self.effects)}"})

    async def payments_exchange(self, order_id: str, line_id: str, sku: str, idempotency_key: str) -> dict[str, Any]:
        """Exchange one order line for another item (a sku); takes one from stock."""
        self.calls += 1
        self._line(order_id, line_id)
        return self._once(idempotency_key, "exchange", {"line_id": line_id, "sku": sku}, order_id=order_id,
                          answer=lambda: {"exchange_id": f"ex_{len(self.effects)}"})

    async def payments_replacement(self, order_id: str, line_id: str, idempotency_key: str) -> dict[str, Any]:
        """Send a replacement of the same item for one order line; refused when it is out of stock."""
        self.calls += 1
        _, line = self._line(order_id, line_id)
        if not line.in_stock:
            raise Refused("out_of_stock", sku=sku_of(line.name))
        return self._once(idempotency_key, "replacement", {"line_id": line_id}, order_id=order_id,
                          answer=lambda: {"replacement_id": f"rp_{len(self.effects)}"})

    async def payments_label(self, order_id: str, line_id: str, free: bool, idempotency_key: str) -> dict[str, Any]:
        """Create a return shipping label for one order line, free or charged."""
        self.calls += 1
        self._line(order_id, line_id)
        return self._once(idempotency_key, "label", {"line_id": line_id, "free": free}, order_id=order_id,
                          answer=lambda: {"label_id": f"lb_{len(self.effects)}", "free": free})

    async def teamchat_request_approval(self, channel: str, subject: str, amount: int, reason: str,
                                        idempotency_key: str) -> dict[str, Any]:
        """Ask a person to approve an amount, in cents. The decision arrives later as an approval.decided event."""
        self.calls += 1
        self._channel(channel)
        approval_id = f"ap_{len(self.approvals) + 1}"
        ticket_id = self.ticket_about(f"{subject} {reason}")
        is_new = idempotency_key not in self._done

        def act() -> None:
            self._check_amount(amount)
            self.approvals[approval_id] = {"channel": channel, "subject": subject, "amount": amount, "reason": reason, "status": "pending", "minute": 0}

        answer = self._once(idempotency_key, "approval", {"approval_id": approval_id}, act, ticket_id=ticket_id, amount_cents=amount,
                            compare=(channel, subject, amount), answer=lambda: {"approval_id": approval_id, "status": "pending"})
        if is_new and (decided := self.on_approval(approval_id, ticket_id)):
            await decided
        return answer

    async def teamchat_get_approval(self, approval_id: str) -> dict[str, Any]:
        """An approval request and its decision, if there is one."""
        self.calls += 1
        if approval_id not in self.approvals:
            raise Refused("approval_unknown")
        return {"approval": self.approvals[approval_id]}

    async def teamchat_post(self, channel: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Post a message to a channel."""
        self.calls += 1
        self._channel(channel)
        return self._once(idempotency_key, "post", {"channel": channel, "text": text},
                          answer=lambda: {"channel": channel, "post_no": sum(e.kind == "post" for e in self.effects)})

    async def policy_list(self) -> dict[str, Any]:
        """The policy pages."""
        self.calls += 1
        return {"pages": [{"id": p.page_id, "title": p.title, "updated": p.updated} for p in self.seed.pages]}

    async def policy_read(self, page_id: str) -> dict[str, Any]:
        """One policy page."""
        self.calls += 1
        if not (page := next((p for p in self.seed.pages if p.page_id == page_id), None)):
            raise Refused("page_unknown")
        return {"page": {"title": page.title, "updated": page.updated, "text": page.text}}

    def decide(self, approval_id: str, decision: str, by: str) -> dict[str, Any]:
        approval = self.approvals[approval_id]
        approval |= {"status": decision}
        return {"approval_id": approval_id, "subject": approval["subject"], "amount": approval["amount"], "decision": decision, "by": by}

    def _once(self, key: str, kind: str, data: dict[str, Any], act: Callable[[], None] = lambda: None, *, answer: Callable[[], dict[str, Any]],
              ticket_id: str | None = None, order_id: str | None = None, amount_cents: int = 0, compare: Any = None) -> dict[str, Any]:
        if not key:
            raise Refused("idempotency_key_missing")
        asked = (kind, compare or (ticket_id, order_id, sorted(data.items())))
        if key in self._done:
            before, answered = self._done[key]
            if before != asked:
                raise Refused("idempotency_conflict")
            return answered
        act()
        self.effects.append(Effect(kind, time.monotonic(), ticket_id, order_id, amount_cents, data))
        self._done[key] = (asked, {"ok": True} | answer())
        return self._done[key][1]

    def _count(self, kind: str, ticket_id: str) -> int:
        return sum(e.kind == kind and e.ticket_id == ticket_id for e in self.effects)

    def order_named_in(self, text: str) -> str:
        return next((o for o in self.orders if re.search(rf"\b{re.escape(o)}\b", text)), "")

    def _help_desk(self) -> None:
        self.calls += 1
        self.help_desk_calls += 1
        if self.is_down() or (self.fail_every and self.help_desk_calls % self.fail_every == 0):
            self.unavailable += 1
            raise Refused("service_unavailable", status=503)

    def _ticket(self, ticket_id: str) -> HelpTicket:
        if ticket_id not in self.tickets:
            raise Refused("ticket_unknown")
        return self.tickets[ticket_id]

    def _order(self, order_id: str) -> ShopOrder:
        if order_id not in self.orders:
            raise Refused("order_unknown")
        return self.orders[order_id]

    def _line(self, order_id: str, line_id: str, or_shipping: bool = False) -> tuple[ShopOrder, Line | None]:
        order = self._order(order_id)
        for line in order.lines:
            if line.line_id == line_id:
                return order, line
        if or_shipping and line_id == SHIPPING and order.shipping_cents:
            return order, None
        raise Refused("line_unknown")

    def _channel(self, channel: str) -> None:
        if channel not in self.CHANNELS:
            raise Refused("channel_unknown")

    @staticmethod
    def _check_amount(amount: int) -> None:
        if amount <= 0:
            raise Refused("amount_invalid")

    @staticmethod
    def _shown(o: ShopOrder) -> dict[str, Any]:
        def line(line_id: str, name: str, paid: int, refunded: int, *, sku: str = "", final_sale: bool = False, parts: dict[str, int] | None = None,
                 credited: int = 0) -> dict[str, Any]:
            listed = [{"part_id": sku_of(n), "name": n, "list_price": p} for n, p in (parts or {}).items()]
            return {"line_id": line_id, "sku": sku or sku_of(name), "name": name, "qty": 1, "paid": paid, "list_price": sum((parts or {}).values()) or paid,
                    "final_sale": final_sale, "parts": listed, "refunded": refunded, "credited": credited, "remaining": paid - refunded}

        lines = {li.line_id: line(li.line_id, li.name, li.price_cents, li.refunded_cents, final_sale=li.final_sale, parts=li.parts, credited=li.credited_cents)
                 for li in o.lines}
        if o.shipping_cents:
            lines[SHIPPING] = line(SHIPPING, "Shipping", o.shipping_cents, o.shipping_refunded_cents, sku="shipping")
        return {"id": o.order_id, "customer": customer_id(o.email), "email": o.email, "delivered_on": o.delivered.isoformat(), "gift": o.gift,
                "dispute_open": o.dispute, "lines": lines}
