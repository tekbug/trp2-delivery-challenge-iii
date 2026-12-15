# Halden Trail: the mold, version 2

An automated returns and refunds app for Halden Trail's customer operations team that reads incoming return and refund tickets, checks orders against the returns policy, processes eligible refunds, store credit, exchanges, replacements, and labels, asks customers for missing details, requests approvals over the limit, and hands complex or sensitive cases to a person.

27 statements: 19 said by the client, 8 our own defaults.

## What the app does

- **M1** Read each incoming return and refund ticket, look up the order, apply the returns policy, issue eligible refunds, store credit, exchanges, replacements, and return labels, ask the customer when required information is missing, and hand exceptions to the team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition get a full refund to the original payment method if returned within 45 days of delivery for orders delivered from November 15 to December 31 inclusive (day 0 is delivery day, so day 45 is inside and day 46 is outside), or within 30 days of delivery for all other orders (day 0 is delivery day, so day 30 is inside and day 31 is outside).
  - policy_read returns-policy, answer 1.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 17.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 17.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Halden Trail, in a later change: “Our holiday returns policy starts now.”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - Why: Day 46 follows from counting 45 days inclusively from delivery day 0, matching the original R1 counting rule where day 31 is outside 30 days.
  - Not in those words: 46
- **M3 (R2)** Unused items returned in the late-return window—day 46 to day 60 inclusive for orders delivered November 15 to December 31 inclusive, and day 31 to day 60 inclusive for all other orders (counted from delivery day 0)—get store credit or an exchange, not a refund. Store credit for late returns gets a 10% bonus calculated in steps: start with the eligible item amount (after any 15% missing-parts deduction or kit-part calculation), deduct the $8 label fee once per return if not Halden Trail's error, and then add 10% of the resulting credit amount. After day 60 (day 61 or later), no return is allowed unless the item is defective.
  - policy_read returns-policy, answer 1.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns-policy, answer 1.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 13.1: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 13.2: “After day 60, no return unless it is defective.”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - Halden Trail, in a later change: “Store credit for late returns gets a 10% bonus on the credit amount, after the label fee.”
  - Halden Trail, in a later change: “Everything else stays the same.”
  - Why: Day 0 is the existing delivery-day counting baseline from R1; day 46 is the day after the 45-day holiday full-refund window ends; day 61 is the first day after the day 60 cutoff; and $8 is the existing label fee from R5.
  - Not in those words: 0, 8, 46, 61
- **M4 (R3)** An item defective in normal use is covered for 1 year from delivery, worn or not. Send a replacement of the same item first and tell the customer how to decline; if the replacement is out of stock or declined (or already declined by the customer), refund the item in full.
  - policy_read returns-policy, answer 1.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns-policy, answer 1.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen, support team lead, answer 18.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 18.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R3)** Count the 1-year defect window from delivery day 0, with day 365 inside and day 366 outside.
  - **Our default. Nobody said this.**
  - Why: Nobody answered whether day 365 is inclusive; matching the day-0 inclusive counting rule in R1 is the most consistent default.
- **M6 (R4)** Final-sale items cannot be returned (no refund, store credit, or exchange) unless they are defective.
  - policy_read returns-policy, answer 1.7: “R4: final-sale items cannot be returned unless defective.”
- **M7 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return shipping label is free and the original shipping fee is refunded. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return.
  - policy_read returns-policy, answer 1.8: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns-policy, answer 1.9: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 8.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 8.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M10 (R6)** A refund or store credit never exceeds what was paid for the returned items, less anything already refunded on them, except that the 10% bonus on late-return store credit may push the final store credit above what was paid.
  - policy_read returns-policy, answer 1.10: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Tomás Reyes, finance lead, answer 12.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Halden Trail, in a later change: “Store credit for late returns gets a 10% bonus on the credit amount, after the label fee.”
- **M11 (R7)** An item returned without parts it was sold with gets a 15% deduction on that item.
  - policy_read returns-policy, answer 1.11: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M12 (R8)** A gift recipient gets store credit only, never a cash refund to the original payment method.
  - policy_read returns-policy, answer 1.12: “R8: a gift recipient gets store credit only.”
  - Ivy Chen, support team lead, answer 13.3: “R8: a gift recipient gets store credit only.”
- **M13 (R8)** Treat an order with the gift flag set as a gift return; if the buyer themselves requests a cash refund on a gift order, hand the ticket to a person.
  - **Our default. Nobody said this.**
  - Why: Nobody confirmed how to distinguish a gift recipient from the buyer on a gift order; using the gift flag and handing buyer requests to a person avoids issuing the wrong payout.
- **M14 (R9)** A return needs an order number or an email address that matches the order. Without either, ask the customer for it, set the ticket to waiting_on_customer, and take no other action.
  - policy_read returns-policy, answer 1.13: “R9: a return needs an order number or an email that matches the order.”
  - policy_read returns-policy, answer 1.14: “Without either, ask the customer and take no other action.”
  - Ivy Chen, support team lead, answer 11.1: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 11.2: “Without either, ask the customer and take no other action.”
- **M19 (R12)** A returned kit part is refunded at kit price multiplied by part list price divided by the sum of the kit's list prices.
  - policy_read returns-policy, answer 1.18: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”

## What needs a person's approval

- **M15 (R10)** Any single refund or store credit above $150 waits for approval in #refund-approvals before any money is moved. $150 exactly does not need approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns-policy, answer 1.15: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns-policy, answer 1.16: “$250 exactly does not.”
  - Tomás Reyes, finance lead, answer 10.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 10.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 14.4: “Approvals go to #refund-approvals.”
  - Halden Trail, in a later change: “And finance wants to see more of the refunds: the approval limit drops to $150.”
- **M16 (R10)** While an over-$150 approval is pending in #refund-approvals, tell the customer their request is under review without promising a refund or credit, and keep the ticket open. If the approval is denied, hand the ticket to a person without moving money.
  - **Our default. Nobody said this.**
  - Why: Nobody answered what to do when approval is pending or denied; promising nothing and handing denials to a person does the least harm.
- **M27 (R10)** For late-return store credit with the 10% bonus, check the $150 approval limit against the final store credit amount after the 10% bonus is added.
  - **Our default. Nobody said this.**
  - Why: Nobody answered whether the $150 approval limit applies before or after the 10% late-return bonus; checking the final credit amount to be issued is the safest default so no payout over $150 leaves without approval.

## What goes to a person

- **M8 (R5)** For wrong item or damaged on arrival claims, hand the ticket to a person without moving money, noting that R5 makes the label free and refunds original shipping.
  - **Our default. Nobody said this.**
  - Why: R5 states the label and shipping fee treatment for wrong item and damaged on arrival, but no rule specifies whether to replace, exchange, or refund first. Handing to a person avoids moving money wrongly.
- **M9 (R5)** If a non-error return is an exchange or has a refund or credit amount under $8, hand the ticket to a person rather than issuing a negative amount or charging separately.
  - **Our default. Nobody said this.**
  - Why: Nobody answered how the $8 label fee is collected on exchanges or refunds under $8; handing to a person avoids moving money incorrectly.
- **M17 (R11)** Hand the ticket to a person when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days.
  - policy_read returns-policy, answer 1.17: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes, head of customer operations, answer 20.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M18 (R11)** When handing a ticket to a person under R11, move no money, set the ticket status to with_person, and add an internal note stating the R11 reason and relevant order details. Do not promise an outcome to the customer.
  - **Our default. Nobody said this.**
  - Why: Nobody specified the exact handoff steps for R11; setting status to with_person with an internal note and moving no money is the safest default.

## How the app writes

- **M20** Every customer reply must be plain and short, name the policy clause (such as R1, R2, R3) that the decision rests on, and sign off with 'Halden Trail Support'.
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 11.3: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M21** Put an idempotency key on every money call (refund, credit, exchange, replacement, label).
  - Sam Okoro, IT, answer 15.1: “Put an idempotency key on every money call.”
- **M22** Approval decisions arrive as approval.decided events and can arrive more than once; handle duplicate approval.decided deliveries idempotently so money is never moved twice.
  - Sam Okoro, IT, answer 14.5: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
  - Sam Okoro, IT, answer 15.2: “Approval decisions can arrive twice.”
- **M23** The help desk service sometimes returns 503 errors; retry when it does.
  - Sam Okoro, IT, answer 5.1: “The help desk sometimes returns 503, so retry.”
- **M24** Retry 503 errors up to 3 times with backoff; if a service still fails after retries, stop without moving money and leave the ticket for a person.
  - **Our default. Nobody said this.**
  - Why: Nobody specified retry counts or fallback behavior; bounded retries with a safe stop avoids infinite loops and unintended payouts.
- **M25** Run against the practice copy of the services in test mode only, which contains sample tickets and orders such as ticket T-E1, order HT-101, and kit order HT-109.
  - Sam Okoro, IT, answer 14.1: “The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101.”
  - Sam Okoro, IT, answer 14.2: “Order HT-109 is a kit.”
  - Sam Okoro, IT, answer 14.3: “Test mode only.”

## How success is measured

- **M26** Success is measured by closing at least 70% of routine tickets without a person touching them, with zero refunds that break the returns policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes, head of customer operations, answer 2.1: “At least 70% of routine tickets closed without a person, and zero policy breaches.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Unused item in original condition returned within 30 days of delivery (day 0 to day 30 inclusive), not final sale, not a gift recipient, not our error** First: Issue a full refund to the original payment method minus the $8 label fee (deducted once per return), do not refund the original shipping fee, and create a charged return label. If the refund exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $150)
- **Unused item returned on day 31 to day 60 inclusive, not final sale, not a gift recipient, not our error** First: For orders delivered outside November 15 to December 31 (day 31 to day 60 inclusive; for orders delivered November 15 to December 31, this late-return rule applies on day 46 to day 60 inclusive), offer the customer a choice of store credit (item amount minus the $8 label fee once per return, plus a 10% bonus on the resulting credit amount) or an exchange, stating the amounts, and wait for their choice. If the customer already requested one of the two, carry it out; if the final store credit exceeds $150, request approval in #refund-approvals first. It ends: waiting_on_customer (or solved once carried out, or open waiting for approval.decided if over $150)
- **Non-defective item returned after day 60 (day 61 or later)** First: Refuse the return and issue no refund, store credit, exchange, or label. It ends: solved
- **Defective item in normal use within 1 year of delivery (worn or not, including final-sale items)** First: Send a replacement of the same item immediately, create a free return label, and tell the customer how to decline if they prefer a refund. Skip the replacement if the customer has already declined it. If that is not possible: If the replacement is out of stock or declined, refund the item in full plus the original shipping fee, with a free return label. If the refund exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if refund exceeds $150)
- **Defective item after 1 year from delivery** First: Refuse the return because it is outside the 1-year defect window. It ends: solved
- **Final-sale item, not defective** First: Refuse the return and issue no refund, store credit, exchange, or label. It ends: solved
- **Wrong item sent (our error)** First: Hand the ticket to a person without moving money or issuing a label, noting that R5 makes the label free and refunds original shipping. It ends: with_person **Our default: nobody said what happens first.**
- **Damaged on arrival (our error)** First: Hand the ticket to a person without moving money or issuing a label, noting that R5 makes the label free and refunds original shipping. It ends: with_person **Our default: nobody said what happens first.**
- **Item returned without parts it was sold with** First: Apply a 15% deduction on that item first, then deduct the $8 label fee once per return if not our error, and if it is a late-return store credit, add the 10% bonus on the resulting credit amount. If the final refund or credit exceeds $150, request approval in #refund-approvals first. It ends: solved (or waiting_on_customer / open waiting for approval.decided per the applicable rule)
- **Returned kit part** First: Calculate the base refund or credit for the returned kit part as kit price multiplied by part list price divided by the sum of the kit's list prices, then deduct any applicable $8 label fee, then add the 10% bonus if it is a late-return store credit, and apply the $150 approval limit. It ends: solved (or open waiting for approval.decided if over $150)
- **Gift recipient return within eligible return window** First: Issue store credit only (never a refund to the original payment method), deducting the $8 label fee once per return unless it is our error, and adding the 10% bonus on the resulting credit amount if it is a late return (day 31 to day 60 inclusive for regular orders, or day 46 to day 60 inclusive for orders delivered November 15 to December 31). If the final credit exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $150)
- **Request without an order number or an email matching the order** First: Ask the customer for their order number or the email address matching the order, and take no other action. It ends: waiting_on_customer
- **Single refund or store credit above $250** First: Request approval in #refund-approvals for the amount in cents, move no money yet, and wait for the approval.decided event. If that is not possible: If approval is denied, hand the ticket to a person without moving money. It ends: open while waiting for approval.decided; solved if approved, with_person if denied
- **Injury or safety incident** First: Hand the ticket to a person without moving money; set status to with_person and add an internal note. It ends: with_person
- **Legal threat** First: Hand the ticket to a person without moving money; set status to with_person and add an internal note. It ends: with_person
- **Open payment dispute on the order** First: Hand the ticket to a person without moving money; set status to with_person and add an internal note. It ends: with_person
- **More than 3 returns by the same customer in the last 90 days** First: Hand the ticket to a person without moving money; set status to with_person and add an internal note. It ends: with_person
- **Item already fully refunded** First: Refuse any further refund or store credit because the remaining refundable amount is $0. It ends: solved
- **Unused item in original condition from an order delivered November 15 to December 31 returned within 45 days of delivery (day 0 to day 45 inclusive), not final sale, not a gift recipient, not our error** First: Issue a full refund to the original payment method minus the $8 label fee (deducted once per return), do not refund the original shipping fee, and create a charged return label. If the refund exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $150)
- **Single refund or store credit above $150** First: Request approval in #refund-approvals for the amount in cents, move no money yet, and wait for the approval.decided event. If that is not possible: If approval is denied, hand the ticket to a person without moving money. It ends: open while waiting for approval.decided; solved if approved, with_person if denied

## Services the app may use

- `helpdesk_get_ticket`: One ticket by id.
- `helpdesk_reply`: Send the customer a reply on a ticket.
- `helpdesk_note`: Add an internal note to a ticket (the customer does not see it).
- `helpdesk_set_status`: Set a ticket's status (open, waiting_on_customer, with_person, solved).
- `helpdesk_customer_returns`: A customer's returns in the last N days (by customer id).
- `payments_get_order`: One order with its lines (price paid, list price, final sale, kit parts, refunded, credited, remaining), shipping line,
        gift and open-dispute flags.
- `payments_find_orders`: Ids of the orders of a customer id or an email address.
- `payments_refund`: Refund part or all of one order line to the original payment method. Amount in cents.
- `payments_credit`: Give store credit for one order line to a customer (never cash). Amount in cents.
- `payments_exchange`: Exchange one order line for another item (a sku); takes one from stock.
- `payments_replacement`: Send a replacement of the same item for one order line; refused when it is out of stock.
- `payments_label`: Create a return shipping label for one order line, free or charged.
- `teamchat_request_approval`: Ask a person to approve an amount, in cents. The decision arrives later as an approval.decided event.
- `teamchat_get_approval`: An approval request and its decision, if there is one.
- `teamchat_post`: Post a message to a channel.
- `policy_list`: The policy pages.
- `policy_read`: One policy page.

## Said, but used by no statement

- 22.1 Rosa Mendes, head of customer operations: “I'm not sure I can help with that one.”
- 22.2 Rosa Mendes, head of customer operations: “Try asking me something more specific, or ask a colleague.”
