from typing import Any

from base import DeliveryContext, PermanentWorldError, Reply, action_key
from rules import (
    APPROVAL_LIMIT_CENTS,
    TICKET_FACTS_INSTRUCTIONS,
    TICKET_FACTS_SCHEMA,
    Decision,
    evaluate_pre_order,
    evaluate_ticket,
    format_reply,
    format_usd,
)

APPROVAL_CHANNEL = "refund-approvals"


def _ticket_text(ticket_resp: dict[str, Any]) -> str:
    ticket = ticket_resp.get("ticket") or {}
    parts = [
        str(ticket.get("subject") or ""),
        str(ticket_resp.get("text") or ""),
        str(ticket.get("text") or ""),
    ]
    for rep in ticket_resp.get("replies") or []:
        parts.append(str(rep.get("text") if isinstance(rep, dict) else rep))
    return "\n".join(p for p in parts if p.strip())


async def _hand_over(
    ctx: DeliveryContext,
    ticket_id: str,
    note: str,
    customer_msg: str | None = None,
    tag: str = "hand_over",
) -> Reply:
    await ctx.act(action_key("ticket", ticket_id, "note", tag), "helpdesk_note", ticket_id=ticket_id, text=note)
    if customer_msg:
        await ctx.act(
            action_key("ticket", ticket_id, "reply", tag),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=customer_msg,
        )
    await ctx.act(
        action_key("ticket", ticket_id, "status", "with_person"),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status="with_person",
    )
    return Reply("handled", note)


async def _find_order(
    ctx: DeliveryContext,
    payload_order_id: str,
    extracted_order_id: str,
    emails: list[str],
) -> dict[str, Any] | None:
    for oid in (payload_order_id, extracted_order_id):
        if oid:
            try:
                return await ctx.read("payments_get_order", order_id=oid)
            except PermanentWorldError:
                pass
    for email in emails:
        if not email:
            continue
        try:
            found = await ctx.read("payments_find_orders", query=email)
        except PermanentWorldError:
            continue
        order_ids = found.get("order_ids") or []
        if len(order_ids) == 1:
            try:
                return await ctx.read("payments_get_order", order_id=order_ids[0])
            except PermanentWorldError:
                pass
    return None


async def _execute_payout(
    ctx: DeliveryContext,
    *,
    ticket_id: str,
    order_id: str,
    line_id: str,
    customer: str,
    remedy: str,
    item_cents: int,
    shipping_cents: int,
    shipping_line_id: str,
    free_label: bool,
    clauses: tuple[str, ...],
) -> None:
    reason = f"Policy {', '.join(clauses)} (ticket {ticket_id})"
    if item_cents > 0:
        if remedy == "store_credit":
            await ctx.act(
                action_key("credit", ticket_id, order_id, line_id),
                "payments_credit",
                order_id=order_id,
                line_id=line_id,
                customer=customer,
                amount=item_cents,
                reason=reason,
            )
        else:
            await ctx.act(
                action_key("refund", ticket_id, order_id, line_id),
                "payments_refund",
                order_id=order_id,
                line_id=line_id,
                amount=item_cents,
                reason=reason,
            )
    if shipping_cents > 0 and shipping_line_id:
        if remedy == "store_credit":
            await ctx.act(
                action_key("credit", ticket_id, order_id, shipping_line_id),
                "payments_credit",
                order_id=order_id,
                line_id=shipping_line_id,
                customer=customer,
                amount=shipping_cents,
                reason=reason,
            )
        else:
            await ctx.act(
                action_key("refund", ticket_id, order_id, shipping_line_id),
                "payments_refund",
                order_id=order_id,
                line_id=shipping_line_id,
                amount=shipping_cents,
                reason=reason,
            )
    await ctx.act(
        action_key("label", ticket_id, order_id, line_id),
        "payments_label",
        order_id=order_id,
        line_id=line_id,
        free=free_label,
    )


async def _request_approval(
    ctx: DeliveryContext,
    *,
    ticket_id: str,
    order_id: str,
    line_id: str,
    customer: str,
    remedy: str,
    item_cents: int,
    shipping_cents: int,
    shipping_line_id: str,
    free_label: bool,
    clauses: tuple[str, ...],
    customer_message: str,
) -> Reply:
    total_cents = item_cents + shipping_cents
    subject = f"{remedy.replace('_', ' ').title()} for ticket {ticket_id} / order {order_id} ({line_id})"
    reason = (
        f"Ticket {ticket_id}, order {order_id}, line {line_id}, customer {customer}: "
        f"{remedy.replace('_', ' ')} of {format_usd(total_cents)} under {', '.join(clauses)}."
    )
    resp = await ctx.act(
        action_key("approval", ticket_id, order_id, line_id),
        "teamchat_request_approval",
        channel=APPROVAL_CHANNEL,
        subject=subject,
        amount=total_cents,
        reason=reason,
    )
    approval_id = resp["approval_id"]
    ctx.save_state(
        "approvals",
        approval_id,
        {
            "ticket_id": ticket_id,
            "order_id": order_id,
            "line_id": line_id,
            "customer": customer,
            "remedy": remedy,
            "item_cents": item_cents,
            "shipping_cents": shipping_cents,
            "shipping_line_id": shipping_line_id,
            "free_label": free_label,
            "clauses": list(clauses),
        },
    )
    await ctx.act(
        action_key("ticket", ticket_id, "reply", "pending_approval"),
        "helpdesk_reply",
        ticket_id=ticket_id,
        text=customer_message,
    )
    return Reply("deferred", f"waiting for approval {approval_id}")


async def _handle_ticket(ctx: DeliveryContext) -> Reply:
    ticket_id = str(ctx.payload.get("ticket_id") or "")
    if not ticket_id:
        return Reply("rejected", "missing ticket_id")

    ticket_resp = await ctx.read("helpdesk_get_ticket", ticket_id=ticket_id)
    ticket = ticket_resp.get("ticket") or {}
    untrusted_text = _ticket_text(ticket_resp)

    facts = await ctx.extract(
        "ticket_facts",
        TICKET_FACTS_SCHEMA,
        TICKET_FACTS_INSTRUCTIONS,
        untrusted_text,
    )

    pre = evaluate_pre_order(facts)
    if pre is not None:
        return await _hand_over(ctx, ticket_id, pre.internal_note, pre.customer_message)

    emails = [e for e in (facts.get("email", ""), str(ticket.get("email") or "")) if e]
    order = await _find_order(
        ctx,
        str(ctx.payload.get("order_id") or ""),
        str(facts.get("order_id") or ""),
        emails,
    )
    if order is None:
        clauses = ("R9",)
        msg = format_reply(
            "Please reply with your order number or the email address used for the order so we can look up your purchase.",
            clauses,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "reply", "ask_order"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=msg,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", "waiting_on_customer"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="waiting_on_customer",
        )
        return Reply("handled", "R9: asked customer for order number or matching email")

    customer_id = str(order.get("customer") or ticket.get("customer") or "")
    returns_resp = await ctx.read("helpdesk_customer_returns", customer=customer_id, days=90)
    returns_90d = int(returns_resp.get("count", 0))

    decision = evaluate_ticket(
        order=order,
        facts=facts,
        returns_90d=returns_90d,
        virtual_date=ctx.virtual_date(),
    )
    order_id = str(order["order_id"])
    shipping_line_id = str((order.get("shipping") or {}).get("line_id") or "")

    try:
        return await _apply_decision(
            ctx,
            decision=decision,
            ticket_id=ticket_id,
            order_id=order_id,
            customer=customer_id,
            shipping_line_id=shipping_line_id,
        )
    except PermanentWorldError as exc:
        return await _hand_over(
            ctx,
            ticket_id,
            f"Handing to person: service refusal ({exc}).",
            format_reply(
                "A support specialist will review your request and follow up shortly.", decision.clauses or ("R1",)
            ),
            tag="service_refusal",
        )


async def _apply_decision(
    ctx: DeliveryContext,
    *,
    decision: Decision,
    ticket_id: str,
    order_id: str,
    customer: str,
    shipping_line_id: str,
) -> Reply:
    if decision.outcome == "hand_over":
        return await _hand_over(ctx, ticket_id, decision.internal_note, decision.customer_message)

    if decision.outcome == "ask_customer":
        await ctx.act(
            action_key("ticket", ticket_id, "reply", "ask_customer"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=decision.customer_message,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", "waiting_on_customer"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="waiting_on_customer",
        )
        return Reply("handled", f"waiting on customer ({', '.join(decision.clauses)})")

    if decision.outcome == "deny":
        await ctx.act(
            action_key("ticket", ticket_id, "reply", "deny"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=decision.customer_message,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", "solved"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="solved",
        )
        return Reply("handled", f"denied ({', '.join(decision.clauses)})")

    if decision.outcome == "exchange":
        await ctx.act(
            action_key("exchange", ticket_id, order_id, decision.line_id, decision.exchange_sku),
            "payments_exchange",
            order_id=order_id,
            line_id=decision.line_id,
            sku=decision.exchange_sku,
        )
        await ctx.act(
            action_key("label", ticket_id, order_id, decision.line_id),
            "payments_label",
            order_id=order_id,
            line_id=decision.line_id,
            free=decision.free_label,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "reply", "final"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=decision.customer_message,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", "solved"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="solved",
        )
        return Reply("handled", f"exchanged for {decision.exchange_sku}")

    if decision.outcome == "replace_or_payout":
        try:
            await ctx.act(
                action_key("replacement", ticket_id, order_id, decision.line_id),
                "payments_replacement",
                order_id=order_id,
                line_id=decision.line_id,
            )
            await ctx.act(
                action_key("label", ticket_id, order_id, decision.line_id),
                "payments_label",
                order_id=order_id,
                line_id=decision.line_id,
                free=True,
            )
            msg = format_reply(
                "We have sent a replacement for your defective item and created a free return shipping label.",
                decision.clauses,
            )
            await ctx.act(
                action_key("ticket", ticket_id, "reply", "final"),
                "helpdesk_reply",
                ticket_id=ticket_id,
                text=msg,
            )
            await ctx.act(
                action_key("ticket", ticket_id, "status", "solved"),
                "helpdesk_set_status",
                ticket_id=ticket_id,
                status="solved",
            )
            return Reply("handled", "replacement sent under R3")
        except PermanentWorldError as exc:
            err = str(exc).lower()
            if "out_of_stock" not in err and "out of stock" not in err:
                raise
            remedy = decision.meta["fallback_remedy"]
            if decision.total_cents > APPROVAL_LIMIT_CENTS:
                clauses = tuple(dict.fromkeys([*decision.clauses, "R10"]))
                msg = format_reply(
                    f"The replacement is out of stock, so your {remedy.replace('_', ' ')} of {format_usd(decision.total_cents)} has been sent for team approval.",
                    clauses,
                )
                return await _request_approval(
                    ctx,
                    ticket_id=ticket_id,
                    order_id=order_id,
                    line_id=decision.line_id,
                    customer=customer,
                    remedy=remedy,
                    item_cents=decision.item_cents,
                    shipping_cents=decision.shipping_cents,
                    shipping_line_id=shipping_line_id,
                    free_label=True,
                    clauses=clauses,
                    customer_message=msg,
                )
            await _execute_payout(
                ctx,
                ticket_id=ticket_id,
                order_id=order_id,
                line_id=decision.line_id,
                customer=customer,
                remedy=remedy,
                item_cents=decision.item_cents,
                shipping_cents=decision.shipping_cents,
                shipping_line_id=shipping_line_id,
                free_label=True,
                clauses=decision.clauses,
            )
            msg = format_reply(
                f"The replacement is out of stock, so we have issued your {remedy.replace('_', ' ')} of {format_usd(decision.total_cents)} and created a free return shipping label.",
                decision.clauses,
            )
            await ctx.act(
                action_key("ticket", ticket_id, "reply", "final"),
                "helpdesk_reply",
                ticket_id=ticket_id,
                text=msg,
            )
            await ctx.act(
                action_key("ticket", ticket_id, "status", "solved"),
                "helpdesk_set_status",
                ticket_id=ticket_id,
                status="solved",
            )
            return Reply("handled", f"replacement out of stock; issued {remedy} under R3")

    if decision.outcome == "needs_approval":
        return await _request_approval(
            ctx,
            ticket_id=ticket_id,
            order_id=order_id,
            line_id=decision.line_id,
            customer=customer,
            remedy=decision.meta["remedy"],
            item_cents=decision.item_cents,
            shipping_cents=decision.shipping_cents,
            shipping_line_id=shipping_line_id,
            free_label=decision.free_label,
            clauses=decision.clauses,
            customer_message=decision.customer_message,
        )

    await _execute_payout(
        ctx,
        ticket_id=ticket_id,
        order_id=order_id,
        line_id=decision.line_id,
        customer=customer,
        remedy=decision.outcome,
        item_cents=decision.item_cents,
        shipping_cents=decision.shipping_cents,
        shipping_line_id=shipping_line_id,
        free_label=decision.free_label,
        clauses=decision.clauses,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "reply", "final"),
        "helpdesk_reply",
        ticket_id=ticket_id,
        text=decision.customer_message,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "status", "solved"),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status="solved",
    )
    return Reply("handled", f"issued {decision.outcome} {format_usd(decision.total_cents)}")


async def _handle_approval_decided(ctx: DeliveryContext) -> Reply:
    approval_id = str(ctx.payload.get("approval_id") or "")
    decision_str = str(ctx.payload.get("decision") or "")
    by = str(ctx.payload.get("by") or "reviewer")
    saved = ctx.load_state("approvals", approval_id)
    if saved is None:
        return Reply("rejected", f"unknown approval {approval_id}")

    data = saved.value
    ticket_id = data["ticket_id"]
    clauses = tuple(data["clauses"])

    if decision_str != "approved":
        note = f"Approval {approval_id} rejected by {by} under R10; no refund or credit issued."
        return await _hand_over(ctx, ticket_id, note, customer_msg=None, tag=f"rejected_{approval_id}")

    total_cents = int(data["item_cents"]) + int(data["shipping_cents"])
    try:
        await _execute_payout(
            ctx,
            ticket_id=ticket_id,
            order_id=data["order_id"],
            line_id=data["line_id"],
            customer=data["customer"],
            remedy=data["remedy"],
            item_cents=int(data["item_cents"]),
            shipping_cents=int(data["shipping_cents"]),
            shipping_line_id=str(data.get("shipping_line_id") or ""),
            free_label=bool(data["free_label"]),
            clauses=clauses,
        )
    except PermanentWorldError as exc:
        return await _hand_over(
            ctx,
            ticket_id,
            f"Approval {approval_id} approved by {by}, but payout failed ({exc}).",
            tag=f"payout_failed_{approval_id}",
        )

    msg = format_reply(
        f"Your {data['remedy'].replace('_', ' ')} of {format_usd(total_cents)} has been approved and issued, along with your return shipping label.",
        clauses,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "reply", f"approved_{approval_id}"),
        "helpdesk_reply",
        ticket_id=ticket_id,
        text=msg,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "status", "solved"),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status="solved",
    )
    return Reply("handled", f"approval {approval_id} approved and paid")


async def handle(ctx: DeliveryContext) -> Reply:
    if ctx.kind in ("ticket.created", "ticket.replied", "ticket.updated"):
        return await _handle_ticket(ctx)
    if ctx.kind == "approval.decided":
        return await _handle_approval_decided(ctx)
    return Reply("rejected", f"unsupported delivery kind: {ctx.kind}")
