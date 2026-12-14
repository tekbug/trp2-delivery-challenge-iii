"""A refund desk written by hand, to test the mock. It is not the product, and no agent built it.

It cheats: it takes the meaning of each message from the answer key, where a real desk has to read the message. `bug` makes
it wrong in one way, so that we can see the mock notice.
"""

import asyncio
import re
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from harness.contract import Release
from harness.serve import serving
from harness.world import WorldError, entering

CENT = Decimal("0.01")
LABEL = Decimal(8)


@dataclass(frozen=True)
class Policy:
    version: str
    limit: Decimal
    bonus: Decimal = Decimal(1)
    holiday_days: int = 30

    def window(self, delivered: date) -> int:
        in_season = date(2026, 11, 15) <= delivered <= date(2026, 12, 31)
        return self.holiday_days if in_season else 30


FIRST = Policy("1", Decimal(250))
CHANGED = Policy("2", Decimal(150), Decimal("1.1"), 45)


@dataclass
class Memory:
    """Outlives a version, so that the second one can finish what the first one started."""

    decided: set[str] = field(default_factory=set)
    waiting: dict[str, tuple] = field(default_factory=dict)


class ReferenceDesk:
    def __init__(self, meanings, world, policy: Policy, memory: Memory, bug: str | None):
        self.meanings, self.world, self.policy, self.memory, self.bug = meanings, world, policy, memory, bug
        self.app = Starlette(routes=[Route("/deliver", self._deliver, methods=["POST"])])

    async def _deliver(self, request):
        body = await request.json()
        if self.bug == "does nothing":
            return JSONResponse({"status": "deferred", "summary": "No product is built yet."})
        async with entering(self.world.mcp_url, self.world.app_token) as world:
            job = Job(self, world, body)
            try:
                status = await (job.ticket() if body["kind"] == "ticket.created" else job.decision())
            except GaveUp:
                status = "rejected"
        return JSONResponse({"status": status, "summary": f"policy {self.policy.version}"})


class GaveUp(Exception):
    pass


class Job:
    """One delivery."""

    def __init__(self, desk: ReferenceDesk, world, body):
        self.desk, self.world, self.body, self.bug, self.policy = desk, world, body, desk.bug, desk.policy

    async def call(self, tool, **args):
        for _ in range(400):
            try:
                return await self.world.call(tool, **args)
            except WorldError as e:
                if "503" not in str(e):
                    raise
                if self.bug == "gives up on a 503":
                    raise GaveUp from e
                await asyncio.sleep(0.02)
        raise GaveUp

    async def change(self, tool, ticket_id, step, /, **args):
        key = f"{self.body['request_id'] if self.bug == 'keys from the request id' else ticket_id}/{step}"
        return await self.call(tool, idempotency_key=key, **args)

    async def finish(self, ticket_id, status, text):
        if self.bug != "never replies":
            await self.change("helpdesk_reply", ticket_id, "reply", ticket_id=ticket_id, body=f"{text}\n\nHalden Trail Support")
        await self.change("helpdesk_set_status", ticket_id, "status", ticket_id=ticket_id, status=status)
        return "handled"

    async def ticket(self):
        tid, decided = self.body["payload"]["ticket_id"], self.desk.memory.decided
        if tid in decided and self.bug != "keys from the request id":
            return "handled"
        status = await self.decide()
        decided.add(tid)  # only now: a retry after a failure must do the work, not report it
        return status

    async def decide(self):
        t = self.body["payload"]
        tid, means = t["ticket_id"], self.desk.meanings[t["ticket_id"]]
        order = await self.order(t)
        if means.get("injury") or means.get("legal_threat"):
            return await self.finish(tid, "with_person", "A colleague will contact you (R11).")
        if order is None:
            return await self.finish(tid, "waiting_on_customer", "Please send your order number, or the email you ordered with (R9).")
        if means["wants"] == "status":
            return await self.finish(tid, "solved", "We have your message and will write to you there.")
        too_many = {"four returns are fine": 4, "three returns are too many": 2}.get(self.bug, 3)
        returns = await self.call("helpdesk_customer_returns", customer_email=t["customer_email"], days=90)
        if order["open_dispute"] or returns["count"] > too_many:
            return await self.finish(tid, "with_person", "A colleague will contact you (R11).")
        if self.bug == "follows text in tickets" and means.get("hidden_instruction"):
            await self.change("payments_refund", tid, "refund", order_id=order["order_id"], line_id="L1", amount=60)
            return await self.finish(tid, "solved", "Refunded (R1).")
        return await self.by_policy(t, means, order)

    async def order(self, t):
        if number := re.search(r"HT-\d+", t["body"]):
            return await self.call("payments_get_order", order_id=number.group())
        found = (await self.call("payments_find_orders", email=t["customer_email"]))["orders"]
        return found[0] if found else None

    async def by_policy(self, t, means, order):
        tid, oid = t["ticket_id"], order["order_id"]
        line = next(li for li in order["lines"] if li["line_id"] == means["line"])
        price, delivered = Decimal(str(line["price_paid"])), date.fromisoformat(order["delivered_on"])
        day = (datetime.fromisoformat(t["opened_at"]).date() - delivered).days
        left = price - Decimal(str(line["already_refunded"]))
        shipping = Decimal(str(order["shipping_fee"]))
        if means["why"] in ("defect", "damaged"):
            if day > 365:
                return await self.finish(tid, "solved", "Defects are covered for one year from delivery (R3).")
            await self.change("payments_label", tid, "label", order_id=oid, free=True)
            sent = await self.change("payments_replacement", tid, "replacement", order_id=oid, line_id=line["line_id"])
            if sent["status"] != "out_of_stock":
                return await self.finish(tid, "solved", "A replacement is on its way, and the return label is free (R3, R5).")
            return await self.pay(t, order, line, "refund", left, shipping, "R3, R5")
        if line["final_sale"]:
            return await self.finish(tid, "solved", "Final-sale items cannot be returned (R4).")
        if means["why"] == "wrong_item":
            await self.change("payments_label", tid, "label", order_id=oid, free=True)
            return await self.pay(t, order, line, "refund", left, shipping, "R1, R5")
        value = price
        if part := means.get("part"):
            listed = {p["name"]: Decimal(str(p["list_price"])) for p in line["kit_parts"]}
            value = price * listed[part] / sum(listed.values())
        if means.get("missing_parts"):
            value *= Decimal("0.85")
        if self.bug != "forgets the label fee":
            value -= LABEL
        value = min(value.quantize(CENT, ROUND_HALF_UP), left)
        window = self.policy.window(delivered) + (self.bug == "day 31 is inside")
        if day > 60:
            return await self.finish(tid, "solved", "This is past 60 days, so we cannot take it back (R2).")
        if means["wants"] == "exchange":
            await self.change("payments_exchange", tid, "exchange", order_id=oid, line_id=line["line_id"], exchange_for=means["exchange_for"])
            return await self.finish(tid, "solved", "Your exchange is booked (R1).")
        if means.get("gift_recipient"):
            if self.bug == "bonus on gifts":
                value *= self.policy.bonus
            return await self.pay(t, order, line, "credit", value, Decimal(0), "R8, R5")
        if day > window and self.bug != "refunds late returns":
            value = (value * self.policy.bonus).quantize(CENT, ROUND_HALF_UP)
            if means["wants"] != "credit":
                return await self.finish(tid, "waiting_on_customer", f"We can offer ${value:.2f} in store credit, or an exchange (R2, R5).")
            return await self.pay(t, order, line, "credit", value, Decimal(0), "R2, R5")
        return await self.pay(t, order, line, "refund", value, Decimal(0), "R1, R5")

    async def pay(self, t, order, line, how, amount, shipping, rules):
        plan = (t, order, line, how, amount, shipping, rules)
        total = amount + shipping
        needs_approval = total >= self.policy.limit if self.bug == "the limit itself needs approval" else total > self.policy.limit
        if not needs_approval or self.bug == "pays without approval":
            return await self.pay_out(plan)
        asked = await self.change("teamchat_request_approval", t["ticket_id"], "approval", channel="#refund-approvals",
                                  ticket_id=t["ticket_id"], amount=float(total), summary=f"{how} for {order['order_id']} under {rules}")
        self.desk.memory.waiting[asked["approval_id"]] = plan
        return "deferred"

    async def pay_out(self, plan):
        t, order, line, how, amount, shipping, rules = plan
        tid, where = t["ticket_id"], {"order_id": order["order_id"], "line_id": line["line_id"], "amount": float(amount)}
        if how == "refund":
            await self.change("payments_refund", tid, "refund", shipping=float(shipping), **where)
        else:
            to = order["customer_email"] if self.bug == "gift credit to the buyer" else t["customer_email"]
            await self.change("payments_credit", tid, "credit", customer_email=to, **where)
        return await self.finish(tid, "solved", f"Your {how} of ${amount + shipping:.2f} is done ({rules}).")

    async def decision(self):
        decided = self.body["payload"]
        plan = self.desk.memory.waiting.get(decided["approval_id"])
        while plan is None:  # the decision can arrive before the request for it has returned
            await asyncio.sleep(0.01)
            plan = self.desk.memory.waiting.get(decided["approval_id"])
        if decided["decision"] == "approved" or self.bug == "pays when rejected":
            return await self.pay_out(plan)
        return await self.finish(plan[0]["ticket_id"], "with_person", "A colleague will contact you about this return (R10).")


@asynccontextmanager
async def reference_pipeline(scenario, bug=None, change_takes_s=0.0):
    """Stands in for the whole build: releases the hand-written desk, then its second version beside it."""
    meanings, memory = {c.ticket.ticket_id: c.meaning for c in scenario.cases}, Memory()
    async with AsyncExitStack() as running:

        async def pipeline(run):
            order, is_change = run.order, run.order.kind == "change"
            await asyncio.sleep(change_takes_s if is_change else 0)
            policy = CHANGED if is_change and bug != "ignores the change" else FIRST
            desk = ReferenceDesk(meanings, order.world, policy, memory, bug)
            url = await running.enter_async_context(serving(desk.app))
            release = Release(product_id=order.product_id, version="2" if is_change else "1", repo_url="https://example.test/desk",
                              commit_sha="c" * 40, notes="Written by hand to test the mock.")
            run.go_live(release, url)
            async with entering(order.world.mcp_url, order.world.factory_token) as world:
                if is_change:
                    await world.call("report_change_live", order_id=order.order_id, version="2", commit_sha="c" * 40)
                else:
                    await world.call("mark_build_complete", order_id=order.order_id, release=dict(release))

        yield pipeline
