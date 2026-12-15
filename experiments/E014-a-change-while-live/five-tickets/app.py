from typing import Any

from base import DeliveryContext, PermanentWorldError, Reply, action_key
from rules import (
    APPROVAL_CHANNEL,
    APPROVAL_LIMIT_CENTS,
    TICKET_EXTRACT_INSTRUCTIONS,
    TICKET_SCHEMA,
    PlannedAction,
    decide_ticket,
    format_dollars,
    format_reply,
)


def _build_untrusted_text(ticket_resp: dict[str, Any]) -> str:
    ticket = ticket_resp.get("ticket") or {}
    parts: list[str] = []
    if subject := str(ticket.get("subject", "")).strip():
        parts.append(f"Subject: {subject}")
    if top_text := str(ticket_resp.get("text", "")).strip():
        parts.append(top_text)
    if inner_text := str(ticket.get("text", "")).strip():
        if inner_text != top_text:
            parts.append(inner_text)
    for rep in ticket_resp.get("replies") or []:
        if isinstance(rep, dict):
            if rtext := str(rep.get("text", "")).strip():
                parts.append(rtext)
        elif isinstance(rep, str) and rep.strip():
            parts.append(rep.strip())
    return "\n".join(parts)


async def _find_order(
    ctx: DeliveryContext,
    payload: dict[str, Any],
    ticket: dict[str, Any],
    facts: dict[str, Any],
) -> dict[str, Any] | None:
    candidate_ids: list[str] = []
    for raw in (payload.get("order_id"), facts.get("order_number")):
        oid = str(raw or "").strip()
        if oid and oid not in candidate_ids:
            candidate_ids.append(oid)

    for oid in candidate_ids:
        try:
            return await ctx.read("payments_get_order", order_id=oid)
        except PermanentWorldError:
            pass

    queries: list[str] = []
    for raw in (facts.get("email_mentioned"), ticket.get("email"), ticket.get("customer")):
        q = str(raw or "").strip()
        if q and q not in queries:
            queries.append(q)

    for q in queries:
        try:
            found = await ctx.read("payments_find_orders", query=q)
        except PermanentWorldError:
            continue
        order_ids = found.get("order_ids") or []
        if order_ids:
            try:
                return await ctx.read("payments_get_order", order_id=order_ids[0])
            except PermanentWorldError:
                continue
    return None


def _serialize_actions(actions: tuple[PlannedAction, ...]) -> list[dict[str, Any]]:
    return [
        {
            "kind": a.kind,
            "order_id": a.order_id,
            "line_id": a.line_id,
            "amount": a.amount,
            "free": a.free,
            "customer": a.customer,
            "sku": a.sku,
            "reason": a.reason,
        }
        for a in actions
    ]


async def _run_action(ctx: DeliveryContext, ticket_id: str, act: dict[str, Any]) -> Any:
    kind = act["kind"]
    order_id = act["order_id"]
    line_id = act["line_id"]
    if kind == "label":
        return await ctx.act(
            action_key("ticket", ticket_id, "label", order_id, line_id),
            "payments_label",
            order_id=order_id,
            line_id=line_id,
            free=bool(act["free"]),
        )
    if kind == "refund":
        return await ctx.act(
            action_key("ticket", ticket_id, "refund", order_id, line_id),
            "payments_refund",
            order_id=order_id,
            line_id=line_id,
            amount=int(act["amount"]),
            reason=str(act["reason"]),
        )
    if kind == "credit":
        return await ctx.act(
            action_key("ticket", ticket_id, "credit", order_id, line_id),
            "payments_credit",
            order_id=order_id,
            line_id=line_id,
            customer=str(act["customer"]),
            amount=int(act["amount"]),
            reason=str(act["reason"]),
        )
    if kind == "exchange":
        return await ctx.act(
            action_key("ticket", ticket_id, "exchange", order_id, line_id),
            "payments_exchange",
            order_id=order_id,
            line_id=line_id,
            sku=str(act["sku"]),
        )
    if kind == "replacement":
        return await ctx.act(
            action_key("ticket", ticket_id, "replacement", order_id, line_id),
            "payments_replacement",
            order_id=order_id,
            line_id=line_id,
        )
    raise ValueError(f"unknown action kind: {kind}")


async def _hand_to_person(
    ctx: DeliveryContext,
    ticket_id: str,
    *,
    tag: str,
    note_text: str,
    reply_text: str,
) -> Reply:
    await ctx.act(
        action_key("ticket", ticket_id, "note", tag),
        "helpdesk_note",
        ticket_id=ticket_id,
        text=note_text,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "reply", tag),
        "helpdesk_reply",
        ticket_id=ticket_id,
        text=reply_text,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "status", tag),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status="with_person",
    )
    return Reply("handled", f"ticket {ticket_id} handed to person ({tag})")


async def _request_approval_and_defer(
    ctx: DeliveryContext,
    *,
    ticket_id: str,
    order_id: str,
    clause: str,
    amount: int,
    subject: str,
    reason: str,
    reply_text: str,
    actions: list[dict[str, Any]],
) -> Reply:
    resp = await ctx.act(
        action_key("ticket", ticket_id, "approval", order_id),
        "teamchat_request_approval",
        channel=APPROVAL_CHANNEL,
        subject=subject,
        amount=amount,
        reason=reason,
    )
    approval_id = str(resp["approval_id"])
    ctx.save_state(
        "approvals",
        approval_id,
        {
            "ticket_id": ticket_id,
            "order_id": order_id,
            "clause": clause,
            "amount": amount,
            "actions": actions,
        },
    )
    await ctx.act(
        action_key("ticket", ticket_id, "reply", "approval_pending"),
        "helpdesk_reply",
        ticket_id=ticket_id,
        text=reply_text,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "status", "approval_pending"),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status="open",
    )
    return Reply("deferred", f"ticket {ticket_id} waiting for approval {approval_id}")


async def _handle_ticket(ctx: DeliveryContext) -> Reply:
    ticket_id = str(ctx.payload.get("ticket_id", "")).strip()
    if not ticket_id:
        return Reply("rejected", "missing ticket_id")

    ticket_resp = await ctx.read("helpdesk_get_ticket", ticket_id=ticket_id)
    ticket = dict(ticket_resp.get("ticket") or {})
    ticket.setdefault("ticket_id", ticket_id)
    untrusted_text = _build_untrusted_text(ticket_resp)

    facts = await ctx.extract(
        "ticket_facts",
        TICKET_SCHEMA,
        TICKET_EXTRACT_INSTRUCTIONS,
        untrusted_text,
    )

    # Check R11 safety/legal threats before order lookup
    if facts.get("injury_or_safety") or facts.get("legal_threat"):
        reason_label = "injury or safety incident" if facts.get("injury_or_safety") else "legal threat"
        return await _hand_to_person(
            ctx,
            ticket_id,
            tag="r11",
            note_text=f"Handed to person under R11: {reason_label} on ticket {ticket_id}.",
            reply_text=format_reply(
                "Under policy R11, a member of our support team will take your request from here."
            ),
        )

    order = await _find_order(ctx, ctx.payload, ticket, facts)
    if order is None:
        await ctx.act(
            action_key("ticket", ticket_id, "reply", "r9"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=format_reply(
                "Under policy R9, we need your order number or the email address matching your order to process a return. "
                "Please reply with one of those details."
            ),
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", "r9"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="waiting_on_customer",
        )
        return Reply("handled", f"ticket {ticket_id} waiting on customer for order info (R9)")

    returns_last_90 = 0
    ticket_customer = str(ticket.get("customer", "")).strip()
    if ticket_customer:
        ret_info = await ctx.read("helpdesk_customer_returns", customer=ticket_customer, days=90)
        returns_last_90 = int(ret_info.get("count", 0))

    decision = decide_ticket(
        ticket=ticket,
        order=order,
        facts=facts,
        returns_last_90=returns_last_90,
        today=ctx.virtual_date(),
    )

    if decision.outcome == "hand_over":
        return await _hand_to_person(
            ctx,
            ticket_id,
            tag=decision.clause.lower().replace(", ", "_"),
            note_text=decision.note_text,
            reply_text=decision.reply_text,
        )

    if decision.outcome == "needs_approval":
        return await _request_approval_and_defer(
            ctx,
            ticket_id=ticket_id,
            order_id=str(order["order_id"]),
            clause=decision.clause,
            amount=decision.approval_amount,
            subject=decision.approval_subject,
            reason=decision.approval_reason,
            reply_text=decision.reply_text,
            actions=_serialize_actions(decision.actions),
        )

    if decision.outcome in ("wait_customer", "refuse", "already_done"):
        tag = decision.outcome
        await ctx.act(
            action_key("ticket", ticket_id, "reply", tag),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=decision.reply_text,
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", tag),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status=decision.status,
        )
        return Reply("handled", f"ticket {ticket_id} {decision.outcome} ({decision.clause})")

    # Execute planned actions
    actions_list = _serialize_actions(decision.actions)
    # Run stock-sensitive actions (replacement/exchange) first so we don't create a label if OOS and waiting on customer
    ordered_actions = sorted(actions_list, key=lambda a: 0 if a["kind"] in ("replacement", "exchange") else 1)

    for act in ordered_actions:
        try:
            await _run_action(ctx, ticket_id, act)
        except PermanentWorldError as exc:
            err_msg = str(exc).lower()
            if act["kind"] in ("replacement", "exchange") and ("out_of_stock" in err_msg or "out of stock" in err_msg or "stock" in err_msg):
                if decision.out_of_stock_reply:
                    await ctx.act(
                        action_key("ticket", ticket_id, "reply", "oos"),
                        "helpdesk_reply",
                        ticket_id=ticket_id,
                        text=decision.out_of_stock_reply,
                    )
                    await ctx.act(
                        action_key("ticket", ticket_id, "status", "oos"),
                        "helpdesk_set_status",
                        ticket_id=ticket_id,
                        status=decision.out_of_stock_status or "waiting_on_customer",
                    )
                    return Reply("handled", f"ticket {ticket_id} exchange out of stock; offered alternatives")

                if decision.fallback_refund_actions:
                    fb_actions = _serialize_actions(decision.fallback_refund_actions)
                    fb_money = sum(int(a["amount"]) for a in fb_actions if a["kind"] in ("refund", "credit"))
                    if fb_money > APPROVAL_LIMIT_CENTS:
                        return await _request_approval_and_defer(
                            ctx,
                            ticket_id=ticket_id,
                            order_id=str(order["order_id"]),
                            clause=f"{decision.fallback_clause}, R10",
                            amount=fb_money,
                            subject=f"Ticket {ticket_id} / Order {order['order_id']} fallback refund",
                            reason=(
                                f"Ticket {ticket_id}, Order {order['order_id']}: replacement out of stock, "
                                f"fallback refund/credit of {format_dollars(fb_money)} under {decision.fallback_clause}."
                            ),
                            reply_text=format_reply(
                                f"The replacement for order {order['order_id']} is out of stock. "
                                f"Under policy {decision.fallback_clause}, your refund of {format_dollars(fb_money)} "
                                "is above $250.00 and is under review for approval under policy R10."
                            ),
                            actions=fb_actions,
                        )
                    for fb in fb_actions:
                        await _run_action(ctx, ticket_id, fb)
                    await ctx.act(
                        action_key("ticket", ticket_id, "reply", "oos_refund"),
                        "helpdesk_reply",
                        ticket_id=ticket_id,
                        text=format_reply(
                            f"The replacement for order {order['order_id']} is currently out of stock. "
                            f"Under policy {decision.fallback_clause}, we have created a free return label and issued "
                            f"a full refund of {format_dollars(fb_money)}."
                        ),
                    )
                    await ctx.act(
                        action_key("ticket", ticket_id, "status", "oos_refund"),
                        "helpdesk_set_status",
                        ticket_id=ticket_id,
                        status="solved",
                    )
                    return Reply("handled", f"ticket {ticket_id} OOS fallback refund ({decision.fallback_clause})")

            return await _hand_to_person(
                ctx,
                ticket_id,
                tag="service_refusal",
                note_text=f"Service refused action {act['kind']} on order {order['order_id']}: {exc}",
                reply_text=format_reply(
                    "We could not complete your request automatically. A member of our support team will take it from here."
                ),
            )

    await ctx.act(
        action_key("ticket", ticket_id, "reply", "done"),
        "helpdesk_reply",
        ticket_id=ticket_id,
        text=decision.reply_text,
    )
    await ctx.act(
        action_key("ticket", ticket_id, "status", "done"),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status=decision.status,
    )
    return Reply("handled", f"ticket {ticket_id} solved ({decision.clause})")


async def _handle_approval_decided(ctx: DeliveryContext) -> Reply:
    approval_id = str(ctx.payload.get("approval_id", "")).strip()
    decision = str(ctx.payload.get("decision", "")).strip().lower()
    if not approval_id:
        return Reply("rejected", "missing approval_id")

    saved = ctx.load_state("approvals", approval_id)
    if saved is None:
        return Reply("rejected", f"unknown approval_id: {approval_id}")

    data = saved.value
    ticket_id = str(data["ticket_id"])
    order_id = str(data["order_id"])
    clause = str(data["clause"])
    amount = int(data["amount"])
    actions: list[dict[str, Any]] = list(data["actions"])

    if decision == "approved":
        for act in actions:
            try:
                await _run_action(ctx, ticket_id, act)
            except PermanentWorldError as exc:
                return await _hand_to_person(
                    ctx,
                    ticket_id,
                    tag=f"approval_err_{approval_id}",
                    note_text=f"Approval {approval_id} approved, but {act['kind']} failed: {exc}",
                    reply_text=format_reply(
                        "Your request was approved, but we hit an issue processing it automatically. "
                        "A member of our support team will take it from here."
                    ),
                )
        await ctx.act(
            action_key("ticket", ticket_id, "reply", f"approved_{approval_id}"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            text=format_reply(
                f"Your request for {format_dollars(amount)} on order {order_id} has been approved under policy {clause} and processed."
            ),
        )
        await ctx.act(
            action_key("ticket", ticket_id, "status", f"approved_{approval_id}"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="solved",
        )
        return Reply("handled", f"approval {approval_id} approved and executed")

    # Declined / rejected (M21)
    by = str(ctx.payload.get("by", "reviewer"))
    return await _hand_to_person(
        ctx,
        ticket_id,
        tag=f"rejected_{approval_id}",
        note_text=f"Approval {approval_id} for {format_dollars(amount)} on order {order_id} was declined by {by} (M21).",
        reply_text=format_reply(
            f"Your request for order {order_id} was reviewed under policy R10 and a member of our support team will take it from here."
        ),
    )


async def handle(ctx: DeliveryContext) -> Reply:
    if ctx.kind.startswith("ticket."):
        return await _handle_ticket(ctx)
    if ctx.kind == "approval.decided":
        return await _handle_approval_decided(ctx)
    return Reply("rejected", f"unsupported delivery kind: {ctx.kind}")
