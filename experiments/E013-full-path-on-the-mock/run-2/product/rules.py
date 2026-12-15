from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from base import days_between, round_whole

APPROVAL_LIMIT_CENTS = 25000
RETURN_LABEL_FEE_CENTS = Decimal(800)
MISSING_PARTS_FACTOR = Decimal("0.85")
REFUND_WINDOW_DAYS = 30
CREDIT_WINDOW_DAYS = 60
DEFECT_WINDOW_DAYS = 365
MAX_RETURNS_90D = 3


def format_usd(cents: int) -> str:
    return f"${Decimal(cents) / Decimal(100):.2f}"


def is_shipping_line(line: dict[str, Any]) -> bool:
    if line.get("is_shipping") is True or line.get("shipping") is True:
        return True
    line_id = str(line.get("line_id") or "").strip().upper()
    sku = str(line.get("sku") or "").strip().upper()
    name = str(line.get("name") or "").strip().lower()
    ltype = str(line.get("type") or "").strip().lower()
    return (
        ltype == "shipping"
        or line_id in {"SHIP", "SHIPPING"}
        or sku in {"SHIP", "SHIPPING"}
        or sku.startswith("SHIP")
        or "shipping" in name
    )


def split_order_lines(order: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    product_lines: list[dict[str, Any]] = []
    raw_ship = order.get("shipping_line") or order.get("shipping")
    shipping_line: dict[str, Any] | None = raw_ship if isinstance(raw_ship, dict) else None
    for line in order.get("lines") or []:
        if not isinstance(line, dict):
            continue
        if is_shipping_line(line):
            shipping_line = line
        else:
            product_lines.append(line)
    return product_lines, shipping_line


def line_remaining_cents(line: dict[str, Any]) -> int:
    if "remaining" in line and line["remaining"] is not None:
        return max(0, int(line["remaining"]))
    paid = int(line.get("paid") or 0)
    refunded = int(line.get("refunded") or 0)
    credited = int(line.get("credited") or 0)
    return max(0, paid - refunded - credited)


@dataclass(frozen=True)
class MatchedItem:
    line: dict[str, Any]
    kit_part: dict[str, Any] | None = None


def match_claimed_items(
    product_lines: list[dict[str, Any]],
    claimed_items: list[str],
) -> tuple[list[MatchedItem], list[str]]:
    if not claimed_items:
        if len(product_lines) == 1:
            return [MatchedItem(line=product_lines[0])], []
        return [], ["ambiguous_order_items"]

    matched: list[MatchedItem] = []
    unmatched: list[str] = []
    for raw in claimed_items:
        q = raw.strip().lower()
        if not q:
            continue
        found: MatchedItem | None = None
        for line in product_lines:
            for part in line.get("kit_parts") or []:
                if not isinstance(part, dict):
                    continue
                part_name = str(part.get("name") or "").strip().lower()
                if part_name and (q == part_name or part_name in q or q in part_name):
                    found = MatchedItem(line=line, kit_part=part)
                    break
            if found:
                break
        if not found:
            for line in product_lines:
                sku = str(line.get("sku") or "").strip().lower()
                name = str(line.get("name") or "").strip().lower()
                lid = str(line.get("line_id") or "").strip().lower()
                if q in {sku, name, lid} or (name and (name in q or q in name)) or (sku and sku in q):
                    found = MatchedItem(line=line)
                    break
        if found:
            matched.append(found)
        else:
            unmatched.append(raw)

    part_line_ids = {str(m.line.get("line_id") or "") for m in matched if m.kit_part is not None}
    deduped: list[MatchedItem] = []
    seen: set[tuple[str, str]] = set()
    for m in matched:
        lid = str(m.line.get("line_id") or "")
        if m.kit_part is None and lid in part_line_ids:
            continue
        key = (lid, str(m.kit_part.get("name") or "").strip().lower() if m.kit_part else "")
        if key not in seen:
            seen.add(key)
            deduped.append(m)
    return deduped, unmatched


@dataclass(frozen=True)
class PayoutLine:
    line_id: str
    amount: int
    reason: str


@dataclass(frozen=True)
class PolicyDecision:
    action: str  # "refund", "credit", "replacement", "exchange", "deny", "handover"
    clauses: list[str] = field(default_factory=list)
    payout_lines: list[PayoutLine] = field(default_factory=list)
    shipping_refund: PayoutLine | None = None
    label_free: bool = False
    label_line_ids: list[str] = field(default_factory=list)
    exchange_line_id: str = ""
    exchange_sku: str = ""
    replacement_line_id: str = ""
    needs_approval: bool = False
    total_payout_cents: int = 0
    note: str = ""
    deny_reason: str = ""


def compute_payout_amounts(
    matched: list[MatchedItem],
    shipping_line: dict[str, Any] | None,
    *,
    is_our_error: bool,
    missing_parts: bool,
    clauses: list[str],
) -> tuple[list[PayoutLine], PayoutLine | None, int]:
    by_line: dict[str, tuple[Decimal, int]] = {}
    for item in matched:
        line = item.line
        lid = str(line.get("line_id") or "")
        paid = Decimal(str(line.get("paid") or 0))
        if item.kit_part is not None:
            kit_parts = [p for p in (line.get("kit_parts") or []) if isinstance(p, dict)]
            total_list = sum(Decimal(str(p.get("list_price") or 0)) for p in kit_parts)
            part_list = Decimal(str(item.kit_part.get("list_price") or 0))
            base = (paid * part_list / total_list) if total_list > 0 else Decimal(0)
        else:
            base = paid
        if missing_parts:
            base = base * MISSING_PARTS_FACTOR
        remaining = line_remaining_cents(line)
        prev_dec, _ = by_line.get(lid, (Decimal(0), remaining))
        by_line[lid] = (min(prev_dec + base, Decimal(remaining)), remaining)

    fee_left = Decimal(0) if is_our_error else RETURN_LABEL_FEE_CENTS
    payout_lines: list[PayoutLine] = []
    reason_str = ", ".join(clauses)
    for line_id, (amount_dec, remaining) in by_line.items():
        deduct = min(amount_dec, fee_left)
        fee_left -= deduct
        final_cents = min(max(0, round_whole(amount_dec - deduct)), remaining)
        payout_lines.append(PayoutLine(line_id=line_id, amount=final_cents, reason=reason_str))

    shipping_refund: PayoutLine | None = None
    if is_our_error and shipping_line is not None and shipping_line.get("line_id"):
        ship_rem = line_remaining_cents(shipping_line)
        if ship_rem > 0:
            shipping_refund = PayoutLine(
                line_id=str(shipping_line["line_id"]),
                amount=ship_rem,
                reason="R5: original shipping refunded for Halden Trail error",
            )

    total_cents = sum(p.amount for p in payout_lines) + (shipping_refund.amount if shipping_refund else 0)
    return payout_lines, shipping_refund, total_cents


def evaluate_policy(
    *,
    order: dict[str, Any],
    facts: dict[str, Any],
    virtual_date: Any,
    returns_90d: int,
    replacement_unavailable: bool = False,
) -> PolicyDecision:
    if order.get("dispute_open"):
        return PolicyDecision(action="handover", clauses=["R11"], note="Open payment dispute on order (R11).")
    if returns_90d > MAX_RETURNS_90D:
        return PolicyDecision(
            action="handover",
            clauses=["R11"],
            note=f"Customer has {returns_90d} returns in the last 90 days (limit {MAX_RETURNS_90D}, R11).",
        )
    delivered_at = order.get("delivered_at")
    if not delivered_at:
        return PolicyDecision(action="handover", clauses=["M22"], note="Order is missing a delivery date (M22).")
    if facts.get("exchange_price_difference") == "yes":
        return PolicyDecision(
            action="handover",
            clauses=["M22"],
            note="Exchange with price difference falls outside written policy (M22).",
        )

    product_lines, shipping_line = split_order_lines(order)
    matched, unmatched = match_claimed_items(product_lines, facts.get("claimed_items") or [])
    if unmatched or not matched:
        return PolicyDecision(
            action="handover",
            clauses=["M22"],
            note=f"Claimed item(s) could not be matched to order: {unmatched or 'none'} (M22).",
        )

    try:
        days = days_between(delivered_at, virtual_date)
    except (ValueError, TypeError):
        return PolicyDecision(action="handover", clauses=["M22"], note="Order has an invalid delivery date (M22).")
    reason = facts.get("reason", "other_or_not_stated")
    condition = facts.get("condition", "not_stated")
    missing_parts = facts.get("missing_parts") == "yes"
    requested = facts.get("requested_resolution", "not_stated")
    declined_replacement = facts.get("declined_replacement") == "yes"
    exchange_sku = str(facts.get("exchange_sku", "") or "").strip()
    is_defective = reason == "defective"
    is_our_error = reason in {"wrong_item", "damaged_on_arrival", "defective"}
    is_gift = bool(order.get("gift")) or facts.get("is_gift_recipient") == "yes"
    has_kit_part = any(m.kit_part is not None for m in matched)
    label_line_ids = list(dict.fromkeys(str(m.line["line_id"]) for m in matched))

    if any(m.line.get("final_sale") for m in matched) and not is_defective:
        return PolicyDecision(
            action="deny",
            clauses=["R4"],
            deny_reason="Final-sale items cannot be returned unless defective.",
        )

    if is_defective:
        if days > DEFECT_WINDOW_DAYS:
            return PolicyDecision(
                action="deny",
                clauses=["R3"],
                deny_reason="Defective items are covered for 1 year from delivery, and this order is past 1 year.",
            )
        if not declined_replacement and not replacement_unavailable and len(matched) == 1 and not has_kit_part:
            return PolicyDecision(
                action="replacement",
                clauses=["R3", "R5"],
                label_free=True,
                label_line_ids=label_line_ids,
                replacement_line_id=str(matched[0].line["line_id"]),
            )
        clauses = ["R3", "R5"]
        if has_kit_part:
            clauses.append("R12")
        if missing_parts:
            clauses.append("R7")
        if is_gift:
            clauses.append("R8")
        payout_lines, shipping_refund, total_cents = compute_payout_amounts(
            matched, shipping_line, is_our_error=True, missing_parts=missing_parts, clauses=clauses
        )
        return PolicyDecision(
            action="credit" if is_gift else "refund",
            clauses=clauses,
            payout_lines=payout_lines,
            shipping_refund=shipping_refund,
            label_free=True,
            label_line_ids=label_line_ids,
            needs_approval=total_cents > APPROVAL_LIMIT_CENTS,
            total_payout_cents=total_cents,
        )

    if condition == "used_or_worn" and not is_our_error:
        return PolicyDecision(
            action="deny",
            clauses=["R1", "R2"],
            deny_reason="Only unused items in original condition are eligible for return unless defective.",
        )

    if days > CREDIT_WINDOW_DAYS:
        return PolicyDecision(
            action="deny",
            clauses=["R2"],
            deny_reason="Returns are not accepted after 60 days from delivery unless the item is defective.",
        )

    if days > REFUND_WINDOW_DAYS:
        clauses = ["R2", "R5"]
        if requested == "exchange" and exchange_sku and len(matched) == 1:
            return PolicyDecision(
                action="exchange",
                clauses=clauses,
                label_free=is_our_error,
                label_line_ids=label_line_ids,
                exchange_line_id=str(matched[0].line["line_id"]),
                exchange_sku=exchange_sku,
            )
        if has_kit_part:
            clauses.append("R12")
        if missing_parts:
            clauses.append("R7")
        if is_gift:
            clauses.append("R8")
        payout_lines, shipping_refund, total_cents = compute_payout_amounts(
            matched, shipping_line, is_our_error=is_our_error, missing_parts=missing_parts, clauses=clauses
        )
        return PolicyDecision(
            action="credit",
            clauses=clauses,
            payout_lines=payout_lines,
            shipping_refund=shipping_refund,
            label_free=is_our_error,
            label_line_ids=label_line_ids,
            needs_approval=total_cents > APPROVAL_LIMIT_CENTS,
            total_payout_cents=total_cents,
        )

    # 0 <= days <= 30 (R1)
    clauses = ["R1", "R5"]
    if requested == "exchange" and exchange_sku and len(matched) == 1:
        return PolicyDecision(
            action="exchange",
            clauses=clauses,
            label_free=is_our_error,
            label_line_ids=label_line_ids,
            exchange_line_id=str(matched[0].line["line_id"]),
            exchange_sku=exchange_sku,
        )
    if has_kit_part:
        clauses.append("R12")
    if missing_parts:
        clauses.append("R7")
    if is_gift:
        clauses.append("R8")
    action = "credit" if (is_gift or requested == "store_credit") else "refund"
    payout_lines, shipping_refund, total_cents = compute_payout_amounts(
        matched, shipping_line, is_our_error=is_our_error, missing_parts=missing_parts, clauses=clauses
    )
    return PolicyDecision(
        action=action,
        clauses=clauses,
        payout_lines=payout_lines,
        shipping_refund=shipping_refund,
        label_free=is_our_error,
        label_line_ids=label_line_ids,
        needs_approval=total_cents > APPROVAL_LIMIT_CENTS,
        total_payout_cents=total_cents,
    )
