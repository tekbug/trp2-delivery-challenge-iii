"""The client's services: their names, inputs and money in cents follow the factory contract's help page and the Halden
Trail world page. What each answer looks like inside is our guess, except where those pages name a field."""

import copy
import time
import zlib
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from mcp.server.mcpserver.exceptions import ToolError

STATUSES = ("open", "waiting_on_customer", "with_person", "solved")
CHANNELS = ("refund-approvals", "refunds", "support")
APPROVALS_CHANNEL = CHANNELS[0]
SHIPPING = "shipping"


def cents(amount: float | str | Decimal) -> int:
    exact = Decimal(str(amount)) * 100
    if exact != exact.to_integral_value():
        raise ValueError(f"an amount has at most two decimals: {amount}")
    return int(exact)


def dollars(amount: int) -> float:
    return float(Decimal(amount) / 100)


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
    version: int = 1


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


class Desk:
    TOOLS = ("helpdesk_get_ticket", "helpdesk_reply", "helpdesk_note", "helpdesk_set_status", "helpdesk_customer_returns",
             "payments_get_order", "payments_find_orders", "payments_refund", "payments_credit", "payments_exchange",
             "payments_replacement", "payments_label", "teamchat_request_approval", "teamchat_get_approval", "teamchat_post",
             "policy_list", "policy_read")

    def __init__(self, seed: Seed, *, fail_every: int = 0, is_down: Callable[[], bool] = lambda: False,
                 on_approval: Callable[[str, str], None] = lambda approval_id, about: None):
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
        replies = [{"text": e.data["text"]} for e in self.effects if e.kind == "reply" and e.ticket_id == ticket_id]
        return {"ticket_id": t.ticket_id, "text": t.body, "replies": replies, "merged_into": None,
                "ticket": {"ticket_id": t.ticket_id, "customer": customer_id(t.email), "email": t.email, "name": t.name,
                           "subject": t.subject, "text": "", "opened_at": t.opened_at.isoformat(), "status": t.status}}

    async def helpdesk_reply(self, ticket_id: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Send the customer a reply on a ticket."""
        self._help_desk()
        self._ticket(ticket_id)
        return self._once(idempotency_key, "reply", {"text": text}, ticket_id=ticket_id)

    async def helpdesk_note(self, ticket_id: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Add an internal note to a ticket (the customer does not see it)."""
        self._help_desk()
        self._ticket(ticket_id)
        return self._once(idempotency_key, "note", {"text": text}, ticket_id=ticket_id)

    async def helpdesk_set_status(self, ticket_id: str, status: str, idempotency_key: str) -> dict[str, Any]:
        """Set a ticket's status (open, waiting_on_customer, with_person, solved)."""
        self._help_desk()
        ticket = self._ticket(ticket_id)
        if status not in STATUSES:
            raise ToolError(f"invalid_status: status must be one of {', '.join(STATUSES)}")

        def act() -> None:
            ticket.status = status

        return self._once(idempotency_key, "status", {"status": status}, act, ticket_id=ticket_id)

    async def helpdesk_customer_returns(self, customer: str, days: int) -> dict[str, Any]:
        """A customer's returns in the last N days (by customer id)."""
        self._help_desk()
        ago = next((d for email, d in self.seed.returns_days_ago.items() if customer_id(email) == customer), [])
        return {"customer": customer, "days": days, "count": sum(d <= days for d in ago)}

    async def payments_get_order(self, order_id: str) -> dict[str, Any]:
        """One order with its lines (price paid, list price, final sale, kit parts, refunded, credited, remaining), shipping line,
        gift and open-dispute flags."""
        self.calls += 1
        return self._shown(self._order(order_id))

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
                raise ToolError(f"exceeds_remaining: {paid - refunded} is left to refund on {line_id}")
            if line:
                line.refunded_cents += amount
            else:
                order.shipping_refunded_cents += amount

        return self._once(idempotency_key, "refund", {"line_id": line_id, "reason": reason}, act, order_id=order_id,
                          amount_cents=amount, compare=(order_id, line_id, amount))

    async def payments_credit(self, order_id: str, line_id: str, customer: str, amount: int, reason: str,
                              idempotency_key: str) -> dict[str, Any]:
        """Give store credit for one order line to a customer (never cash). Amount in cents."""
        self.calls += 1
        _, line = self._line(order_id, line_id)

        def act() -> None:
            self._check_amount(amount)
            line.credited_cents += amount

        return self._once(idempotency_key, "credit", {"line_id": line_id, "to": customer.strip().lower(), "reason": reason}, act,
                          order_id=order_id, amount_cents=amount, compare=(order_id, line_id, customer, amount))

    async def payments_exchange(self, order_id: str, line_id: str, sku: str, idempotency_key: str) -> dict[str, Any]:
        """Exchange one order line for another item (a sku); takes one from stock."""
        self.calls += 1
        self._line(order_id, line_id)
        return self._once(idempotency_key, "exchange", {"line_id": line_id, "sku": sku}, order_id=order_id)

    async def payments_replacement(self, order_id: str, line_id: str, idempotency_key: str) -> dict[str, Any]:
        """Send a replacement of the same item for one order line; refused when it is out of stock."""
        self.calls += 1
        _, line = self._line(order_id, line_id)
        if not line.in_stock:
            raise ToolError(f"out_of_stock: no {line.name} is left to send")
        return self._once(idempotency_key, "replacement", {"line_id": line_id}, order_id=order_id)

    async def payments_label(self, order_id: str, line_id: str, free: bool, idempotency_key: str) -> dict[str, Any]:
        """Create a return shipping label for one order line, free or charged."""
        self.calls += 1
        self._line(order_id, line_id)
        return self._once(idempotency_key, "label", {"line_id": line_id, "free": free}, order_id=order_id)

    async def teamchat_request_approval(self, channel: str, subject: str, amount: int, reason: str,
                                        idempotency_key: str) -> dict[str, Any]:
        """Ask a person to approve an amount, in cents. The decision arrives later as an approval.decided event."""
        self.calls += 1
        self._channel(channel)
        approval_id = f"apr_{len(self.approvals) + 1:03}"
        ticket_id = self.ticket_about(f"{subject} {reason}")

        def act() -> None:
            self._check_amount(amount)
            self.approvals[approval_id] = {"approval_id": approval_id, "subject": subject, "amount": amount, "status": "pending",
                                           "decision": None, "by": None}
            self.on_approval(approval_id, ticket_id)

        return self._once(idempotency_key, "approval", {"approval_id": approval_id, "status": "pending"}, act,
                          ticket_id=ticket_id, amount_cents=amount, compare=(channel, subject, amount))

    async def teamchat_get_approval(self, approval_id: str) -> dict[str, Any]:
        """An approval request and its decision, if there is one."""
        self.calls += 1
        if approval_id not in self.approvals:
            raise ToolError(f"approval_unknown: {approval_id}")
        return self.approvals[approval_id]

    async def teamchat_post(self, channel: str, text: str, idempotency_key: str) -> dict[str, Any]:
        """Post a message to a channel."""
        self.calls += 1
        self._channel(channel)
        return self._once(idempotency_key, "post", {"channel": channel, "text": text})

    async def policy_list(self) -> dict[str, Any]:
        """The policy pages."""
        self.calls += 1
        return {"pages": [{"page_id": p.page_id, "title": p.title, "version": p.version} for p in self.seed.pages]}

    async def policy_read(self, page_id: str) -> dict[str, Any]:
        """One policy page."""
        self.calls += 1
        if not (page := next((p for p in self.seed.pages if p.page_id == page_id), None)):
            raise ToolError(f"page_unknown: {page_id}")
        return {"page_id": page.page_id, "title": page.title, "version": page.version, "text": page.text}

    def decide(self, approval_id: str, decision: str, by: str) -> dict[str, Any]:
        approval = self.approvals[approval_id]
        approval |= {"status": "decided", "decision": decision, "by": by}
        return {k: approval[k] for k in ("approval_id", "subject", "amount", "decision", "by")}

    def _once(self, key: str, kind: str, data: dict[str, Any], act: Callable[[], None] = lambda: None, *,
              ticket_id: str | None = None, order_id: str | None = None, amount_cents: int = 0, compare: Any = None) -> dict[str, Any]:
        if not key:
            raise ToolError("invalid_arguments: an idempotency_key is needed")
        asked = (kind, compare or (ticket_id, order_id, sorted(data.items())))
        if key in self._done:
            before, answer = self._done[key]
            if before != asked:
                raise ToolError("idempotency_conflict: this idempotency_key was used for a different call")
            return answer
        act()
        self.effects.append(Effect(kind, time.monotonic(), ticket_id, order_id, amount_cents, data))
        answer = {f"{kind}_id": f"{kind}_{len(self.effects):04}", "status": "ok"} | ({"amount": amount_cents} if amount_cents else {}) | data
        self._done[key] = (asked, answer)
        return answer

    def _help_desk(self) -> None:
        self.calls += 1
        self.help_desk_calls += 1
        if self.is_down() or (self.fail_every and self.help_desk_calls % self.fail_every == 0):
            self.unavailable += 1
            raise ToolError("service_unavailable: 503, the help desk did not answer")

    def _ticket(self, ticket_id: str) -> HelpTicket:
        if ticket_id not in self.tickets:
            raise ToolError(f"ticket_unknown: {ticket_id}")
        return self.tickets[ticket_id]

    def _order(self, order_id: str) -> ShopOrder:
        if order_id not in self.orders:
            raise ToolError(f"order_unknown: {order_id}")
        return self.orders[order_id]

    def _line(self, order_id: str, line_id: str, or_shipping: bool = False) -> tuple[ShopOrder, Line | None]:
        order = self._order(order_id)
        for line in order.lines:
            if line.line_id == line_id:
                return order, line
        if or_shipping and line_id == SHIPPING and order.shipping_cents:
            return order, None
        raise ToolError(f"line_unknown: {line_id} on {order_id}")

    @staticmethod
    def _channel(channel: str) -> None:
        if channel not in CHANNELS:
            raise ToolError(f"channel_unknown: {channel}")

    @staticmethod
    def _check_amount(amount: int) -> None:
        if amount <= 0:
            raise ToolError("invalid_amount: an amount is a whole number of cents above zero")

    @staticmethod
    def _shown(o: ShopOrder) -> dict[str, Any]:
        def line(li: Line) -> dict[str, Any]:
            parts = [{"name": n, "list_price": p} for n, p in li.parts.items()]
            return {"line_id": li.line_id, "sku": li.name.upper().replace(" ", "-").replace(",", ""), "name": li.name, "paid": li.price_cents,
                    "list_price": li.price_cents, "final_sale": li.final_sale, "kit_parts": parts, "refunded": li.refunded_cents,
                    "credited": li.credited_cents, "remaining": li.price_cents - li.refunded_cents}

        shipping = {"line_id": SHIPPING, "paid": o.shipping_cents, "refunded": o.shipping_refunded_cents,
                    "remaining": o.shipping_cents - o.shipping_refunded_cents}
        return {"order_id": o.order_id, "customer": customer_id(o.email), "email": o.email, "gift": o.gift,
                "delivered_at": o.delivered.isoformat(), "dispute_open": o.dispute, "currency": "USD",
                "lines": [line(li) for li in o.lines], "shipping": shipping if o.shipping_cents else None}
