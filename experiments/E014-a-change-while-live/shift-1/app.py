from typing import Any

from base import DeliveryContext, PermanentWorldError, Reply, action_key
from rules import (
    APPROVAL_CHANNEL,
    TICKET_FACTS_INSTRUCTIONS,
    TICKET_FACTS_SCHEMA,
    evaluate_return,
    format_usd,
    match_returned_items,
    shipping_refund_cents,
    sign_reply,
    split_order_lines,
)


def _combine_ticket_text(ticket_data: dict[str, Any]) -> str:
    ticket = ticket_data.get("ticket") or {}
    parts: list[str] = []
    if subject := ticket.get("subject"):
        parts.append(f"Subject: {subject}")
    if body := (ticket_data.get("text") or ticket.get("text") or ""):
        parts.append(body)
    for rep in ticket_data.get("replies") or []:
        if isinstance(rep, dict) and rep.get("text"):
            parts.append(str(rep["text"]))
        elif isinstance(rep, str):
            parts.append(rep)
    return "\n\n".join(parts)


async def _handoff(ctx: DeliveryContext, ticket_id: str, note: str, summary: str) -> Reply:
    await ctx.act(action_key("note", ticket_id, "handoff"), "helpdesk_note", ticket_id=ticket_id, text=note)
    await ctx.act(action_key("status", ticket_id, "with_person"), "helpdesk_set_status", ticket_id=ticket_id, status="with_person")
    return Reply("handled", summary)


async def _find_order(ctx: DeliveryContext, order_id: str, email: str) -> tuple[dict[str, Any] | None, bool]:
    if order_id:
        try:
            return await ctx.read("payments_get_order", order_id=order_id), False
        except PermanentWorldError:
            pass
    if email:
        found = await ctx.read("payments_find_orders", query=email)
        order_ids = found.get("order_ids") or []
        if len(order_ids) == 1:
            try:
                return await ctx.read("payments_get_order", order_id=order_ids[0]), False
            except PermanentWorldError:
                return None, False
        if len(order_ids) > 1:
            return None, True
    return None, False


async def _issue_money_and_close(
    ctx: DeliveryContext,
    *,
    ticket_id: str,
    order_id: str,
    line_id: str,
    customer: str,
    action_kind: str,
    amount_cents: int,
    clause: str,
    reason: str,
    free_label: bool,
    shipping_line_id: str | None,
    ship_cents: int,
    out_of_stock: bool = False,
) -> Reply:
    try:
        if action_kind == "credit":
            await ctx.act(
                action_key("credit", ticket_id, order_id, line_id),
                "payments_credit",
                order_id=order_id,
                line_id=line_id,
                customer=customer,
                amount=amount_cents,
                reason=f"{reason} ({clause})",
            )
            outcome = f"store credit of {format_usd(amount_cents)}"
        else:
            await ctx.act(
                action_key("refund", ticket_id, order_id, line_id),
                "payments_refund",
                order_id=order_id,
                line_id=line_id,
                amount=amount_cents,
                reason=f"{reason} ({clause})",
            )
            outcome = f"refund of {format_usd(amount_cents)} to your original payment method"
    except PermanentWorldError as exc:
        return await _handoff(ctx, ticket_id, f"Payment action refused ({clause}): {exc}", "handoff: payment refused")

    if shipping_line_id and ship_cents > 0:
        await ctx.act(
            action_key("refund-shipping", ticket_id, order_id, shipping_line_id),
            "payments_refund",
            order_id=order_id,
            line_id=shipping_line_id,
            amount=ship_cents,
            reason=f"original shipping refund (R5)",
        )

    await ctx.act(
        action_key("label", ticket_id, order_id, line_id),
        "payments_label",
        order_id=order_id,
        line_id=line_id,
        free=free_label,
    )

    label_note = "a free return shipping label" if free_label else "a return shipping label ($8.00 fee deducted)"
    extra = " Because a replacement is out of stock, we" if out_of_stock else " We"
    ship_note = f" We also refunded your original shipping fee of {format_usd(ship_cents)}." if (shipping_line_id and ship_cents > 0) else ""
    body = f"Under policy {clause},{extra} have issued a {outcome} and {label_note}.{ship_note}"
    await ctx.act(action_key("reply", ticket_id, "resolved"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
    await ctx.act(action_key("status", ticket_id, "solved"), "helpdesk_set_status", ticket_id=ticket_id, status="solved")
    return Reply("handled", f"{action_kind} {format_usd(amount_cents)} ({clause})")


async def _request_approval(
    ctx: DeliveryContext,
    *,
    ticket_id: str,
    order_id: str,
    line_id: str,
    customer: str,
    action_kind: str,
    amount_cents: int,
    clause: str,
    reason: str,
    free_label: bool,
    shipping_line_id: str | None,
    ship_cents: int,
    out_of_stock: bool = False,
) -> Reply:
    label_word = "store credit" if action_kind == "credit" else "refund"
    subject = f"Ticket {ticket_id} / Order {order_id} ({line_id}): {label_word} {format_usd(amount_cents)}"
    approval_reason = (
        f"Ticket {ticket_id}, Order {order_id}, Line {line_id}, Customer {customer}: "
        f"{label_word} of {format_usd(amount_cents)} exceeds $250.00 limit (R10; {clause}: {reason})."
    )
    res = await ctx.act(
        action_key("approval", ticket_id, order_id, line_id),
        "teamchat_request_approval",
        channel=APPROVAL_CHANNEL,
        subject=subject,
        amount=amount_cents,
        reason=approval_reason,
    )
    approval_id = str(res["approval_id"])
    ctx.save_state(
        "approvals",
        approval_id,
        {
            "ticket_id": ticket_id,
            "order_id": order_id,
            "line_id": line_id,
            "customer": customer,
            "action_kind": action_kind,
            "amount_cents": amount_cents,
            "clause": clause,
            "reason": reason,
            "free_label": free_label,
            "shipping_line_id": shipping_line_id,
            "ship_cents": ship_cents,
            "out_of_stock": out_of_stock,
        },
    )
    body = (
        f"Under policy R10 ({clause}), your {label_word} of {format_usd(amount_cents)} requires team approval "
        f"because it is over $250.00. We have submitted it for review and will follow up once approved."
    )
    await ctx.act(action_key("reply", ticket_id, "pending-approval"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
    await ctx.act(action_key("status", ticket_id, "open"), "helpdesk_set_status", ticket_id=ticket_id, status="open")
    return Reply("deferred", f"awaiting approval {approval_id}")


async def _handle_ticket(ctx: DeliveryContext) -> Reply:
    ticket_id = str(ctx.payload.get("ticket_id") or "")
    if not ticket_id:
        return Reply("rejected", "missing ticket_id")

    ticket_data = await ctx.read("helpdesk_get_ticket", ticket_id=ticket_id)
    ticket = ticket_data.get("ticket") or {}
    untrusted_text = _combine_ticket_text(ticket_data)
    facts = await ctx.extract("ticket_facts", TICKET_FACTS_SCHEMA, TICKET_FACTS_INSTRUCTIONS, untrusted_text)

    if facts.get("injury_or_safety"):
        return await _handoff(ctx, ticket_id, "R11: Ticket mentions an injury or safety incident.", "handoff: injury/safety (R11)")
    if facts.get("legal_threat"):
        return await _handoff(ctx, ticket_id, "R11: Ticket contains a legal threat.", "handoff: legal threat (R11)")

    order_id = str(ctx.payload.get("order_id") or facts.get("order_id") or "").strip()
    email = str(facts.get("email") or ticket.get("email") or "").strip()
    order, multiple_orders = await _find_order(ctx, order_id, email)
    if order is None:
        if multiple_orders:
            body = "Under policy R9, we found multiple orders for your email. Please reply with your order number so we can help."
        else:
            body = "Under policy R9, we need an order number or an email address that matches your order to process a return. Please reply with one of those."
        await ctx.act(action_key("reply", ticket_id, "need-order"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
        await ctx.act(action_key("status", ticket_id, "waiting_on_customer"), "helpdesk_set_status", ticket_id=ticket_id, status="waiting_on_customer")
        return Reply("handled", "waiting for order number or email (R9)")

    resolved_order_id = str(order["order_id"])
    customer = str(order.get("customer") or ticket.get("customer") or "")

    if order.get("dispute_open"):
        return await _handoff(ctx, ticket_id, f"R11: Order {resolved_order_id} has an open payment dispute.", "handoff: open dispute (R11)")

    if customer:
        ret_info = await ctx.read("helpdesk_customer_returns", customer=customer, days=90)
        if int(ret_info.get("count", 0)) > 3:
            return await _handoff(
                ctx,
                ticket_id,
                f"R11: Customer {customer} has {ret_info['count']} returns in the last 90 days (>3).",
                "handoff: >3 returns in 90 days (R11)",
            )

    if facts.get("reason") == "wrong_item":
        return await _handoff(
            ctx,
            ticket_id,
            f"Wrong item reported on order {resolved_order_id} (R5: our error; handing over to support team).",
            "handoff: wrong item",
        )

    item_lines, shipping_line = split_order_lines(order)
    selected_items = match_returned_items(item_lines, list(facts.get("returned_items") or []))
    if len(selected_items) != 1:
        return await _handoff(
            ctx,
            ticket_id,
            f"Could not uniquely match returned item(s) on order {resolved_order_id}.",
            "handoff: ambiguous items",
        )

    selected = selected_items[0]
    line_id = str(selected.line["line_id"])
    decision = evaluate_return(order=order, selected=selected, facts=facts, today=ctx.virtual_date())

    if decision.kind == "refuse":
        body = f"Under policy {decision.clause}, this item is not eligible for return because {decision.reason}."
        await ctx.act(action_key("reply", ticket_id, "refused"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
        await ctx.act(action_key("status", ticket_id, "solved"), "helpdesk_set_status", ticket_id=ticket_id, status="solved")
        return Reply("handled", f"refused ({decision.clause})")

    if decision.kind == "offer_r2":
        body = (
            f"Under policy {decision.clause}, unused items returned between day 31 and day 60 are eligible for "
            f"store credit of {format_usd(decision.amount_cents)} (after the $8.00 return label fee) or an exchange. "
            f"Please reply to let us know whether you prefer store credit or an exchange (and which SKU you would like)."
        )
        await ctx.act(action_key("reply", ticket_id, "offer-r2"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
        await ctx.act(action_key("status", ticket_id, "waiting_on_customer"), "helpdesk_set_status", ticket_id=ticket_id, status="waiting_on_customer")
        return Reply("handled", f"offered R2 choice ({format_usd(decision.amount_cents)})")

    if decision.kind == "exchange":
        try:
            await ctx.act(
                action_key("exchange", ticket_id, resolved_order_id, line_id, decision.exchange_sku),
                "payments_exchange",
                order_id=resolved_order_id,
                line_id=line_id,
                sku=decision.exchange_sku,
            )
        except PermanentWorldError as exc:
            return await _handoff(ctx, ticket_id, f"Exchange refused ({decision.clause}): {exc}", "handoff: exchange refused")
        await ctx.act(
            action_key("label", ticket_id, resolved_order_id, line_id),
            "payments_label",
            order_id=resolved_order_id,
            line_id=line_id,
            free=False,
        )
        body = (
            f"Under policy {decision.clause}, we have created an exchange for {decision.exchange_sku} "
            f"and issued a return shipping label ($8.00 label fee applies)."
        )
        await ctx.act(action_key("reply", ticket_id, "exchange"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
        await ctx.act(action_key("status", ticket_id, "solved"), "helpdesk_set_status", ticket_id=ticket_id, status="solved")
        return Reply("handled", f"exchange {decision.exchange_sku} ({decision.clause})")

    shipping_line_id = str(shipping_line["line_id"]) if (decision.refund_shipping and shipping_line) else None
    ship_cents = shipping_refund_cents(shipping_line) if decision.refund_shipping else 0

    if decision.kind == "replace_or_refund":
        try:
            await ctx.act(
                action_key("replacement", ticket_id, resolved_order_id, line_id),
                "payments_replacement",
                order_id=resolved_order_id,
                line_id=line_id,
            )
        except PermanentWorldError:
            action_kind = "credit" if decision.is_gift else "refund"
            if decision.needs_approval:
                return await _request_approval(
                    ctx,
                    ticket_id=ticket_id,
                    order_id=resolved_order_id,
                    line_id=line_id,
                    customer=customer,
                    action_kind=action_kind,
                    amount_cents=decision.amount_cents,
                    clause=decision.clause,
                    reason="replacement out of stock",
                    free_label=True,
                    shipping_line_id=shipping_line_id,
                    ship_cents=ship_cents,
                    out_of_stock=True,
                )
            return await _issue_money_and_close(
                ctx,
                ticket_id=ticket_id,
                order_id=resolved_order_id,
                line_id=line_id,
                customer=customer,
                action_kind=action_kind,
                amount_cents=decision.amount_cents,
                clause=decision.clause,
                reason="replacement out of stock",
                free_label=True,
                shipping_line_id=shipping_line_id,
                ship_cents=ship_cents,
                out_of_stock=True,
            )

        if shipping_line_id and ship_cents > 0:
            await ctx.act(
                action_key("refund-shipping", ticket_id, resolved_order_id, shipping_line_id),
                "payments_refund",
                order_id=resolved_order_id,
                line_id=shipping_line_id,
                amount=ship_cents,
                reason="original shipping refund (R5)",
            )
        await ctx.act(
            action_key("label", ticket_id, resolved_order_id, line_id),
            "payments_label",
            order_id=resolved_order_id,
            line_id=line_id,
            free=True,
        )
        ship_note = f" We also refunded your original shipping fee of {format_usd(ship_cents)}." if (shipping_line_id and ship_cents > 0) else ""
        body = (
            f"Under policy {decision.clause}, we have sent a replacement of the same item and issued a free return shipping label.{ship_note} "
            f"If you prefer to decline the replacement and receive a full refund instead, please reply to this ticket."
        )
        await ctx.act(action_key("reply", ticket_id, "replacement"), "helpdesk_reply", ticket_id=ticket_id, text=sign_reply(body))
        await ctx.act(action_key("status", ticket_id, "solved"), "helpdesk_set_status", ticket_id=ticket_id, status="solved")
        return Reply("handled", f"replacement sent ({decision.clause})")

    # refund or credit
    if decision.needs_approval:
        return await _request_approval(
            ctx,
            ticket_id=ticket_id,
            order_id=resolved_order_id,
            line_id=line_id,
            customer=customer,
            action_kind=decision.kind,
            amount_cents=decision.amount_cents,
            clause=decision.clause,
            reason=decision.reason,
            free_label=decision.free_label,
            shipping_line_id=shipping_line_id,
            ship_cents=ship_cents,
        )

    return await _issue_money_and_close(
        ctx,
        ticket_id=ticket_id,
        order_id=resolved_order_id,
        line_id=line_id,
        customer=customer,
        action_kind=decision.kind,
        amount_cents=decision.amount_cents,
        clause=decision.clause,
        reason=decision.reason,
        free_label=decision.free_label,
        shipping_line_id=shipping_line_id,
        ship_cents=ship_cents,
    )


async def _handle_approval_decided(ctx: DeliveryContext) -> Reply:
    approval_id = str(ctx.payload.get("approval_id") or "")
    decision = str(ctx.payload.get("decision") or "").lower()
    saved = ctx.load_state("approvals", approval_id)
    if saved is None:
        return Reply("handled", f"unknown approval {approval_id}")

    data = saved.value
    ticket_id = data["ticket_id"]
    if decision != "approved":
        by = ctx.payload.get("by", "reviewer")
        return await _handoff(
            ctx,
            ticket_id,
            f"Approval {approval_id} was {decision or 'declined'} by {by} (R10). Handing over to support team without moving money.",
            f"approval {approval_id} declined",
        )

    return await _issue_money_and_close(
        ctx,
        ticket_id=ticket_id,
        order_id=data["order_id"],
        line_id=data["line_id"],
        customer=data["customer"],
        action_kind=data["action_kind"],
        amount_cents=int(data["amount_cents"]),
        clause=data["clause"],
        reason=data["reason"],
        free_label=bool(data["free_label"]),
        shipping_line_id=data.get("shipping_line_id"),
        ship_cents=int(data.get("ship_cents", 0)),
        out_of_stock=bool(data.get("out_of_stock", False)),
    )


async def handle(ctx: DeliveryContext) -> Reply:
    if ctx.kind.startswith("ticket."):
        return await _handle_ticket(ctx)
    if ctx.kind == "approval.decided":
        return await _handle_approval_decided(ctx)
    return Reply("rejected", f"unsupported delivery kind: {ctx.kind}")
