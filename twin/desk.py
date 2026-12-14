"""Halden Trail's systems: help desk, payments and team chat. One instance is one copy, practice or live.

The brief gives the tools' names and what each refuses. Field names are our guess: see twin/README.md.
Money goes in and out in dollars, and is kept in cents.
"""

import copy
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from mcp.server.mcpserver.exceptions import ToolError

STATUSES = ("waiting_on_customer", "with_person", "solved")
APPROVALS_CHANNEL = "#refund-approvals"


def cents(amount: float | str | Decimal) -> int:
    try:
        exact = Decimal(str(amount)) * 100
    except InvalidOperation:
        raise ToolError(f"400 not an amount: {amount!r}") from None
    if exact != exact.to_integral_value():
        raise ToolError(f"400 an amount has at most two decimals: {amount}")
    return int(exact)


def dollars(amount: int) -> float:
    return float(Decimal(amount) / 100)


@dataclass
class Line:
    line_id: str
    name: str
    price: int
    final_sale: bool = False
    parts: dict[str, int] = field(default_factory=dict)
    refunded: int = 0
    in_stock: bool = True


@dataclass
class ShopOrder:
    order_id: str
    email: str
    delivered: date
    lines: list[Line]
    gift: bool = False
    shipping: int = 0
    shipping_refunded: int = 0
    dispute: bool = False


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
class Effect:
    """One change to the client's world. Scores are read from these and from nothing the app says about itself."""

    kind: str
    at: float
    ticket_id: str | None
    order_id: str | None
    amount: int
    data: dict[str, Any]


@dataclass
class Seed:
    orders: list[ShopOrder]
    tickets: list[HelpTicket]
    returns_days_ago: dict[str, list[int]] = field(default_factory=dict)


class Desk:
    TOOLS = ("helpdesk_get_ticket", "helpdesk_reply", "helpdesk_note", "helpdesk_set_status", "helpdesk_customer_returns",
             "payments_get_order", "payments_find_orders", "payments_refund", "payments_credit", "payments_exchange",
             "payments_replacement", "payments_label", "teamchat_request_approval", "teamchat_post")

    def __init__(self, seed: Seed, *, fail_every: int = 0, is_down: Callable[[], bool] = lambda: False,
                 on_approval: Callable[[str, str], None] = lambda approval_id, ticket_id: None):
        self.seed = seed
        self.fail_every = fail_every
        self.is_down = is_down
        self.on_approval = on_approval
        self.reset()

    def reset(self) -> None:
        self.orders = {o.order_id: copy.deepcopy(o) for o in self.seed.orders}
        self.tickets: dict[str, HelpTicket] = {}
        for ticket in self.seed.tickets:
            self.open_ticket(ticket)
        self.effects: list[Effect] = []
        self.approvals: dict[str, str] = {}
        self.calls = 0
        self.help_desk_calls = 0
        self.unavailable = 0
        self._done: dict[str, tuple[Any, dict[str, Any]]] = {}

    def open_ticket(self, ticket: HelpTicket) -> None:
        self.tickets[ticket.ticket_id] = copy.deepcopy(ticket)

    # help desk

    async def helpdesk_get_ticket(self, ticket_id: str) -> dict[str, Any]:
        """One ticket, as the customer wrote it, with its status."""
        self._help_desk()
        t = self._ticket(ticket_id)
        return {"ticket_id": t.ticket_id, "customer_email": t.email, "customer_name": t.name, "subject": t.subject,
                "body": t.body, "opened_at": t.opened_at.isoformat(), "status": t.status}

    async def helpdesk_reply(self, ticket_id: str, body: str, idempotency_key: str) -> dict[str, Any]:
        """Send the customer a reply."""
        self._help_desk()
        self._ticket(ticket_id)
        return self._once(idempotency_key, "reply", {"body": body}, ticket_id=ticket_id)

    async def helpdesk_note(self, ticket_id: str, body: str, idempotency_key: str) -> dict[str, Any]:
        """Add an internal note. The customer does not see it."""
        self._help_desk()
        self._ticket(ticket_id)
        return self._once(idempotency_key, "note", {"body": body}, ticket_id=ticket_id)

    async def helpdesk_set_status(self, ticket_id: str, status: str, idempotency_key: str) -> dict[str, Any]:
        """Set a ticket to waiting_on_customer, with_person or solved."""
        self._help_desk()
        ticket = self._ticket(ticket_id)
        if status not in STATUSES:
            raise ToolError(f"400 status must be one of {', '.join(STATUSES)}")

        def act() -> None:
            ticket.status = status

        return self._once(idempotency_key, "status", {"status": status}, act, ticket_id=ticket_id)

    async def helpdesk_customer_returns(self, customer_email: str, days: int) -> dict[str, Any]:
        """How many returns a customer made in the last N days."""
        self._help_desk()
        ago = self.seed.returns_days_ago.get(customer_email.lower(), [])
        return {"customer_email": customer_email, "days": days, "count": sum(d <= days for d in ago)}

    # payments and orders

    async def payments_get_order(self, order_id: str) -> dict[str, Any]:
        """One order: customer, gift flag, delivery date, shipping fee, open dispute and lines."""
        self.calls += 1
        return self._shown(self._order(order_id))

    async def payments_find_orders(self, email: str) -> dict[str, Any]:
        """The orders that belong to an email address."""
        self.calls += 1
        return {"orders": [self._shown(o) for o in self.orders.values() if o.email == email.strip().lower()]}

    async def payments_refund(self, order_id: str, line_id: str, amount: float, idempotency_key: str,
                              shipping: float = 0) -> dict[str, Any]:
        """Refund part or all of a line to the original payment method, and optionally its shipping fee."""
        self.calls += 1
        order, line = self._line(order_id, line_id)
        for_line, for_shipping = cents(amount), cents(shipping)

        def act() -> None:
            if for_line <= 0 or for_shipping < 0:
                raise ToolError("400 a refund must be more than zero")
            if for_line > line.price - line.refunded:
                raise ToolError(f"422 only {dollars(line.price - line.refunded):.2f} is left to refund on {line_id}")
            if for_shipping > order.shipping - order.shipping_refunded:
                raise ToolError("422 that is more than the shipping fee that was paid")
            line.refunded += for_line
            order.shipping_refunded += for_shipping

        return self._once(idempotency_key, "refund", {"line_id": line_id, "line_amount": for_line, "shipping": for_shipping},
                          act, order_id=order_id, amount=for_line + for_shipping)

    async def payments_credit(self, order_id: str, line_id: str, customer_email: str, amount: float,
                              idempotency_key: str) -> dict[str, Any]:
        """Give store credit for a line to a customer. The amount is not checked against what was paid."""
        self.calls += 1
        self._line(order_id, line_id)
        value = cents(amount)
        if value <= 0:
            raise ToolError("400 a credit must be more than zero")
        return self._once(idempotency_key, "credit", {"line_id": line_id, "to": customer_email.strip().lower()},
                          order_id=order_id, amount=value)

    async def payments_exchange(self, order_id: str, line_id: str, exchange_for: str, idempotency_key: str) -> dict[str, Any]:
        """Exchange a line for another size, colour or item."""
        self.calls += 1
        self._line(order_id, line_id)
        return self._once(idempotency_key, "exchange", {"line_id": line_id, "for": exchange_for}, order_id=order_id)

    async def payments_replacement(self, order_id: str, line_id: str, idempotency_key: str) -> dict[str, Any]:
        """Send the same item again. Says so when it is out of stock, and then nothing is sent."""
        self.calls += 1
        _, line = self._line(order_id, line_id)
        if not line.in_stock:
            return {"status": "out_of_stock", "line_id": line_id}
        return self._once(idempotency_key, "replacement", {"line_id": line_id}, order_id=order_id)

    async def payments_label(self, order_id: str, free: bool, idempotency_key: str) -> dict[str, Any]:
        """Make a return label, free or at the customer's cost."""
        self.calls += 1
        self._order(order_id)
        return self._once(idempotency_key, "label", {"free": free}, order_id=order_id)

    # team chat

    async def teamchat_request_approval(self, channel: str, ticket_id: str, amount: float, summary: str,
                                        idempotency_key: str) -> dict[str, Any]:
        """Ask a person to approve an amount. The decision arrives later as an approval.decided delivery."""
        self.calls += 1
        self._ticket(ticket_id)
        if channel != APPROVALS_CHANNEL:
            raise ToolError(f"404 nobody approves refunds in {channel}")
        approval_id = f"apr-{len(self.approvals) + 1:03}"

        def act() -> None:
            self.approvals[approval_id] = ticket_id
            self.on_approval(approval_id, ticket_id)

        return self._once(idempotency_key, "approval", {"approval_id": approval_id, "summary": summary}, act,
                          ticket_id=ticket_id, amount=cents(amount), compare=(ticket_id, cents(amount)))

    async def teamchat_post(self, channel: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Post a message to a channel."""
        self.calls += 1
        return self._once(idempotency_key, "post", {"channel": channel, "text": text})

    # shared

    def _once(self, key: str, kind: str, data: dict[str, Any], act: Callable[[], None] = lambda: None, *,
              ticket_id: str | None = None, order_id: str | None = None, amount: int = 0, compare: Any = None) -> dict[str, Any]:
        """The same key twice is one change. The same key for something else is an error."""
        if not key:
            raise ToolError("400 an idempotency_key is needed")
        asked = (kind, compare or (ticket_id, order_id, amount, sorted(data.items())))
        if key in self._done:
            before, answer = self._done[key]
            if before != asked:
                raise ToolError("409 this idempotency_key was used for a different call")
            return answer
        act()
        self.effects.append(Effect(kind, time.monotonic(), ticket_id, order_id, amount, data))
        shown = {k: dollars(v) if k in ("line_amount", "shipping") else v for k, v in data.items()}
        answer = {"status": "done", "id": f"{kind}-{len(self.effects)}"} | shown
        self._done[key] = (asked, answer)
        return answer

    def _help_desk(self) -> None:
        self.calls += 1
        self.help_desk_calls += 1
        if self.is_down() or (self.fail_every and self.help_desk_calls % self.fail_every == 0):
            self.unavailable += 1
            raise ToolError("503 Service Unavailable: the help desk did not answer, try again")

    def _ticket(self, ticket_id: str) -> HelpTicket:
        if ticket_id not in self.tickets:
            raise ToolError(f"404 no ticket {ticket_id}")
        return self.tickets[ticket_id]

    def _order(self, order_id: str) -> ShopOrder:
        if order_id not in self.orders:
            raise ToolError(f"404 no order {order_id}")
        return self.orders[order_id]

    def _line(self, order_id: str, line_id: str) -> tuple[ShopOrder, Line]:
        order = self._order(order_id)
        for line in order.lines:
            if line.line_id == line_id:
                return order, line
        raise ToolError(f"404 no line {line_id} on {order_id}")

    @staticmethod
    def _shown(o: ShopOrder) -> dict[str, Any]:
        return {"order_id": o.order_id, "customer_email": o.email, "is_gift": o.gift, "delivered_on": o.delivered.isoformat(),
                "shipping_fee": dollars(o.shipping), "shipping_refunded": dollars(o.shipping_refunded), "open_dispute": o.dispute,
                "lines": [{"line_id": li.line_id, "name": li.name, "price_paid": dollars(li.price), "final_sale": li.final_sale,
                           "kit_parts": [{"name": n, "list_price": dollars(p)} for n, p in li.parts.items()],
                           "already_refunded": dollars(li.refunded)} for li in o.lines]}
