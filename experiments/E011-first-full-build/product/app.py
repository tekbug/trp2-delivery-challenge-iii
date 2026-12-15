from decimal import Decimal
from typing import Any

from base import DeliveryContext, Reply, WorldCallError, action_key, days_between, round_money
from rules import (
    APPROVAL_CHANNEL,
    EXTRACT_INSTRUCTIONS,
    FACTS_SCHEMA,
    MAX_ROUTINE_RETURNS,
    RETURNS_LOOKBACK_DAYS,
    ZERO,
    approval_needed,
    defect_covered,
    net_amount,
    signed,
    window_outcome,
)


async def handle(ctx: DeliveryContext) -> Reply:
    if ctx.kind == "approval.decided":
        return await _handle_approval(ctx)
    if ctx.kind in {"ticket.created", "ticket.updated", "ticket.replied", "ticket"}:
        return await _handle_ticket(ctx)
    return Reply("rejected", f"unsupported delivery kind: {ctx.kind}")


async def _hand_over(ctx: DeliveryContext, ticket_id: str, note: str, summary: str) -> Reply:
    try:
        await ctx.act(action_key(ticket_id, "handover", "note"), "helpdesk_note", ticket_id=ticket_id, body=note)
    except WorldCallError:
        pass
    try:
        await ctx.act(
            action_key(ticket_id, "handover", "status"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="with_person",
        )
    except WorldCallError:
        pass
    return Reply("handled", summary)


async def _handle_ticket(ctx: DeliveryContext) -> Reply:
    ticket_id = str(ctx.payload["ticket_id"])
    try:
        ticket = await ctx.read("helpdesk_get_ticket", ticket_id=ticket_id)
    except WorldCallError as exc:
        return await _hand_over(ctx, ticket_id, f"Help desk read failed: {exc}", "handover: helpdesk error")

    body = str(ticket.get("body") or ticket.get("message") or "")
    facts = await ctx.extract("return_facts", FACTS_SCHEMA, EXTRACT_INSTRUCTIONS, body)

    if facts.get("injury_or_safety") or facts.get("legal_threat"):
        reason = "injury/safety incident" if facts.get("injury_or_safety") else "legal threat"
        return await _hand_over(ctx, ticket_id, f"R11 handover: {reason}.", f"R11 handover: {reason}")

    order_id = facts.get("order_id") or ticket.get("order_id")
    email = facts.get("email") or ticket.get("customer_email") or ticket.get("email")

    if not order_id and not email:
        await ctx.act(
            action_key(ticket_id, "r9", "reply"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            body=signed("Under R9, please provide your order number or the email address used on the order."),
        )
        await ctx.act(
            action_key(ticket_id, "r9", "status"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="waiting_on_customer",
        )
        return Reply("handled", "R9: requested order number or email")

    try:
        order = await _lookup_order(ctx, order_id, email)
    except WorldCallError as exc:
        return await _hand_over(ctx, ticket_id, f"Payments lookup failed: {exc}", "handover: payments error")

    if order is None:
        await ctx.act(
            action_key(ticket_id, "r9", "missing-order", "reply"),
            "helpdesk_reply",
            ticket_id=ticket_id,
            body=signed("Under R9, we could not find a matching order. Please share your order number or order email."),
        )
        await ctx.act(
            action_key(ticket_id, "r9", "missing-order", "status"),
            "helpdesk_set_status",
            ticket_id=ticket_id,
            status="waiting_on_customer",
        )
        return Reply("handled", "R9: order not found")

    oid = str(order["order_id"])
    customer_email = str(order.get("customer_email") or email or "")

    if order.get("open_dispute"):
        return await _hand_over(ctx, ticket_id, f"R11 handover: open payment dispute on {oid}.", "R11 handover: open dispute")

    try:
        ret_info = await ctx.read("helpdesk_customer_returns", customer_email=customer_email, days=RETURNS_LOOKBACK_DAYS)
    except WorldCallError as exc:
        return await _hand_over(ctx, ticket_id, f"Help desk returns check failed: {exc}", "handover: helpdesk error")

    returns_count = int(ret_info.get("count", 0)) if isinstance(ret_info, dict) else int(ret_info)
    if returns_count > MAX_ROUTINE_RETURNS:
        return await _hand_over(
            ctx,
            ticket_id,
            f"R11 handover: {returns_count} returns in last {RETURNS_LOOKBACK_DAYS} days.",
            "R11 handover: return count",
        )

    lines = _select_lines(order, facts.get("line_ids") or [])
    if not lines:
        return await _hand_over(ctx, ticket_id, f"No matching lines found on order {oid}.", "handover: no matching lines")

    for line in lines:
        lid = str(line["line_id"])
        existing = ctx.load_state("processed_line", f"{oid}:{lid}")
        if existing is not None and existing.value.get("ticket_id") != ticket_id:
            return await _hand_over(
                ctx,
                ticket_id,
                f"Duplicate return request for {oid}/{lid} (already handled on {existing.value.get('ticket_id')}).",
                "handover: duplicate",
            )

    days = days_between(order["delivered_at"], ctx.virtual_date())
    defective = bool(facts.get("defective"))
    our_error = defective or bool(facts.get("wrong_item")) or bool(facts.get("damaged_on_arrival"))
    missing_parts = bool(facts.get("missing_parts"))
    is_gift = bool(order.get("gift"))
    wants = (facts.get("wants") or "").lower()
    exchange_for = facts.get("exchange_for")
    shipping_fee = round_money(order.get("shipping_fee") or 0) if our_error else ZERO

    try:
        return await _process_lines(
            ctx=ctx,
            ticket_id=ticket_id,
            order=order,
            lines=lines,
            customer_email=customer_email,
            days=days,
            defective=defective,
            our_error=our_error,
            missing_parts=missing_parts,
            is_gift=is_gift,
            wants=wants,
            exchange_for=exchange_for,
            shipping_fee=shipping_fee,
        )
    except WorldCallError as exc:
        return await _hand_over(ctx, ticket_id, f"Service error during processing: {exc}", "handover: service error")


async def _lookup_order(ctx: DeliveryContext, order_id: str | None, email: str | None) -> dict[str, Any] | None:
    if order_id:
        order = await ctx.read("payments_get_order", order_id=str(order_id))
        return order if order and order.get("order_id") else None
    if email:
        res = await ctx.read("payments_find_orders", email=str(email))
        orders = res.get("orders", []) if isinstance(res, dict) else list(res)
        if not orders:
            return None
        first = orders[0]
        if "lines" in first:
            return first
        return await ctx.read("payments_get_order", order_id=str(first["order_id"]))
    return None


def _select_lines(order: dict[str, Any], requested_ids: list[str]) -> list[dict[str, Any]]:
    all_lines = list(order.get("lines") or [])
    if not requested_ids:
        return all_lines
    wanted = set(requested_ids)
    matched = [line for line in all_lines if str(line["line_id"]) in wanted]
    return matched or all_lines


async def _process_lines(
    *,
    ctx: DeliveryContext,
    ticket_id: str,
    order: dict[str, Any],
    lines: list[dict[str, Any]],
    customer_email: str,
    days: int,
    defective: bool,
    our_error: bool,
    missing_parts: bool,
    is_gift: bool,
    wants: str,
    exchange_for: str | None,
    shipping_fee: Decimal,
) -> Reply:
    oid = str(order["order_id"])

    for line in lines:
        if line.get("final_sale") and not defective:
            await ctx.act(
                action_key(ticket_id, oid, "r4", "reply"),
                "helpdesk_reply",
                ticket_id=ticket_id,
                body=signed("Under R4, final-sale items cannot be returned unless defective."),
            )
            await ctx.act(
                action_key(ticket_id, oid, "r4", "status"),
                "helpdesk_set_status",
                ticket_id=ticket_id,
                status="solved",
            )
            return Reply("handled", "R4: final sale denied")

    if defective:
        if not defect_covered(days):
            await ctx.act(
                action_key(ticket_id, oid, "r3", "expired", "reply"),
                "helpdesk_reply",
                ticket_id=ticket_id,
                body=signed("Under R3, defective items are covered for 1 year from delivery, so this item is outside the warranty window."),
            )
            await ctx.act(
                action_key(ticket_id, oid, "r3", "expired", "status"),
                "helpdesk_set_status",
                ticket_id=ticket_id,
                status="solved",
            )
            return Reply("handled", "R3: outside 1-year warranty")
        if wants != "refund":
            all_replaced = True
            for line in lines:
                lid = str(line["line_id"])
                res = await ctx.act(
                    action_key(oid, lid, "replacement"),
                    "payments_replacement",
                    order_id=oid,
                    line_id=lid,
                )
                if isinstance(res, dict) and res.get("out_of_stock"):
                    all_replaced = False
                    break
                ctx.save_state("processed_line", f"{oid}:{lid}", {"ticket_id": ticket_id, "outcome": "replacement"})
            if all_replaced:
                await ctx.act(action_key(oid, ticket_id, "label"), "payments_label", order_id=oid, free=True)
                await ctx.act(
                    action_key(ticket_id, oid, "r3", "replace", "reply"),
                    "helpdesk_reply",
                    ticket_id=ticket_id,
                    body=signed("Under R3 and R5, we are sending a replacement and a free return label."),
                )
                await ctx.act(
                    action_key(ticket_id, oid, "r3", "replace", "status"),
                    "helpdesk_set_status",
                    ticket_id=ticket_id,
                    status="solved",
                )
                return Reply("handled", "R3: replacement issued")
        outcome = "credit" if is_gift else "refund"
        clauses = ["R3", "R5"] + (["R8"] if is_gift else [])
    else:
        outcome, window_clause = window_outcome(days)
        if outcome is None:
            await ctx.act(
                action_key(ticket_id, oid, "r2", "expired", "reply"),
                "helpdesk_reply",
                ticket_id=ticket_id,
                body=signed("Under R2, non-defective returns are not allowed more than 60 days after delivery."),
            )
            await ctx.act(
                action_key(ticket_id, oid, "r2", "expired", "status"),
                "helpdesk_set_status",
                ticket_id=ticket_id,
                status="solved",
            )
            return Reply("handled", "R2: outside 60-day window")
        clauses = [window_clause]
        if wants == "exchange" and exchange_for:
            for line in lines:
                lid = str(line["line_id"])
                await ctx.act(
                    action_key(oid, lid, "exchange"),
                    "payments_exchange",
                    order_id=oid,
                    line_id=lid,
                    exchange_for=exchange_for,
                )
                ctx.save_state("processed_line", f"{oid}:{lid}", {"ticket_id": ticket_id, "outcome": "exchange"})
            await ctx.act(action_key(oid, ticket_id, "label"), "payments_label", order_id=oid, free=our_error)
            await ctx.act(
                action_key(ticket_id, oid, "exchange", "reply"),
                "helpdesk_reply",
                ticket_id=ticket_id,
                body=signed(f"Under {window_clause} and R5, your exchange for {exchange_for} and return label have been issued."),
            )
            await ctx.act(
                action_key(ticket_id, oid, "exchange", "status"),
                "helpdesk_set_status",
                ticket_id=ticket_id,
                status="solved",
            )
            return Reply("handled", f"{window_clause}: exchange issued")
        if is_gift:
            outcome = "credit"
            clauses.append("R8")
        clauses.append("R5")

    if missing_parts:
        clauses.append("R7")
    if any(line.get("kit_price") is not None for line in lines):
        clauses.append("R12")

    plan: list[dict[str, Any]] = []
    total = ZERO
    for idx, line in enumerate(lines):
        apply_label_fee = (not our_error) and idx == 0
        amt = net_amount(line, missing_parts=missing_parts, label_fee=apply_label_fee)
        line_ship = shipping_fee if (our_error and outcome == "refund" and idx == 0) else ZERO
        plan.append({"line_id": str(line["line_id"]), "amount": str(amt), "shipping": str(line_ship)})
        total += amt + line_ship

    total = round_money(total)
    if approval_needed(total):
        approval_res = await ctx.act(
            action_key(oid, ticket_id, "approval"),
            "teamchat_request_approval",
            channel=APPROVAL_CHANNEL,
            ticket_id=ticket_id,
            amount=float(total),
            summary=f"Order {oid} {outcome} ${total} ({', '.join(clauses)})",
        )
        approval_id = str((approval_res or {}).get("approval_id") or f"{oid}:{ticket_id}")
        ctx.save_state(
            "pending_approval",
            approval_id,
            {
                "ticket_id": ticket_id,
                "order_id": oid,
                "customer_email": customer_email,
                "outcome": outcome,
                "our_error": our_error,
                "clauses": clauses,
                "plan": plan,
                "total": str(total),
            },
        )
        return Reply("deferred", f"R10: awaiting approval {approval_id} for ${total}")

    await _execute_money_plan(ctx, ticket_id, oid, customer_email, outcome, our_error, clauses, plan, total)
    return Reply("handled", f"{outcome} ${total} issued")


async def _execute_money_plan(
    ctx: DeliveryContext,
    ticket_id: str,
    oid: str,
    customer_email: str,
    outcome: str,
    our_error: bool,
    clauses: list[str],
    plan: list[dict[str, Any]],
    total: Decimal,
) -> None:
    for item in plan:
        lid = item["line_id"]
        amt = float(Decimal(item["amount"]))
        ship = float(Decimal(item["shipping"]))
        if outcome == "refund":
            await ctx.act(
                action_key(oid, lid, "refund"),
                "payments_refund",
                order_id=oid,
                line_id=lid,
                amount=amt,
                shipping=ship,
            )
        else:
            await ctx.act(
                action_key(oid, lid, "credit"),
                "payments_credit",
                order_id=oid,
                line_id=lid,
                customer_email=customer_email,
                amount=amt,
            )
        ctx.save_state("processed_line", f"{oid}:{lid}", {"ticket_id": ticket_id, "outcome": outcome})

    await ctx.act(action_key(oid, ticket_id, "label"), "payments_label", order_id=oid, free=our_error)
    clause_text = ", ".join(dict.fromkeys(clauses))
    label_text = "free return label" if our_error else "return label ($8 fee deducted)"
    kind_text = "refund to your original payment method" if outcome == "refund" else "store credit"
    await ctx.act(
        action_key(ticket_id, oid, outcome, "reply"),
        "helpdesk_reply",
        ticket_id=ticket_id,
        body=signed(f"Under {clause_text}, we issued a {kind_text} of ${total:.2f} and a {label_text}."),
    )
    await ctx.act(
        action_key(ticket_id, oid, outcome, "status"),
        "helpdesk_set_status",
        ticket_id=ticket_id,
        status="solved",
    )


async def _handle_approval(ctx: DeliveryContext) -> Reply:
    approval_id = str(ctx.payload.get("approval_id") or "")
    decision = str(ctx.payload.get("decision") or ctx.payload.get("status") or "").lower()
    if not approval_id:
        return Reply("rejected", "missing approval_id")
    if not ctx.claim_once("approval_decided", approval_id, {"decision": decision}):
        return Reply("handled", f"duplicate approval {approval_id} ignored")

    saved = ctx.load_state("pending_approval", approval_id)
    if saved is None:
        return Reply("rejected", f"unknown approval {approval_id}")

    data = saved.value
    ticket_id = str(data["ticket_id"])
    oid = str(data["order_id"])

    if decision != "approved":
        return await _hand_over(
            ctx,
            ticket_id,
            f"Approval {approval_id} denied in {APPROVAL_CHANNEL}; handing over without issuing funds.",
            f"approval {approval_id} denied",
        )

    try:
        await _execute_money_plan(
            ctx,
            ticket_id,
            oid,
            str(data["customer_email"]),
            str(data["outcome"]),
            bool(data["our_error"]),
            list(data["clauses"]) + ["R10"],
            list(data["plan"]),
            Decimal(str(data["total"])),
        )
    except WorldCallError as exc:
        return await _hand_over(ctx, ticket_id, f"Service error after approval: {exc}", "handover: service error")

    return Reply("handled", f"approval {approval_id} applied")
