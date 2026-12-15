# Halden Trail: the mold, version 1

An automated returns and refunds assistant for Halden Trail's customer operations team that reads incoming support tickets, checks orders against the returns policy, processes eligible refunds, store credits, exchanges, replacements, and return labels, requests missing information from customers, and hands over exceptions to staff.

22 statements: 19 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming outdoor gear return or refund request ticket (about 400 per week), look up the order, apply Halden Trail's returns policy, issue the appropriate refund, store credit, exchange, replacement, or return label, ask the customer when required information is missing, and hand over non-routine cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - Ivy Chen, support team lead, answer 13.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 13.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Tomás Reyes, finance lead, answer 7.4: “Refunds go to the original payment method.”
- **M3 (R2)** Unused items returned from day 31 through day 60 after delivery (where the day of delivery is day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - Ivy Chen, support team lead, answer 36.1: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 36.2: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 13.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement first; if the replacement is out of stock or the customer declines it, refund the item in full to the original payment method.
  - Ivy Chen, support team lead, answer 13.3: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 13.4: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Tomás Reyes, finance lead, answer 7.4: “Refunds go to the original payment method.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - Ivy Chen, support team lead, answer 25.1: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return.
  - Tomás Reyes, finance lead, answer 7.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 7.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed the amount paid for the returned items, less anything already refunded on them.
  - Tomás Reyes, finance lead, answer 7.3: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - Ivy Chen, support team lead, answer 13.5: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, not a refund to the original payment method.
  - Ivy Chen, support team lead, answer 10.1: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. Without either, ask the customer for it, set the ticket to waiting_on_customer, and take no other action.
  - Ivy Chen, support team lead, answer 13.6: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 13.7: “Without either, ask the customer and take no other action.”
- **M11 (R12)** A returned part of a kit is refunded at: kit price multiplied by the part's list price, divided by the sum of the kit's list prices.
  - Ivy Chen, support team lead, answer 45.1: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”

## What needs a person's approval

- **M12 (R10)** Any single refund or store credit strictly above $250 must wait for approval in the #refund-approvals team chat channel before money or credit is issued. A refund or credit of $250.00 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 8.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 8.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 18.1: “Approvals go to #refund-approvals.”
- **M13** When an approval request in #refund-approvals is denied, do not issue the refund or store credit; add an internal note recording the denial and hand the ticket over to a person with status with_person.
  - **Our default. Nobody said this.**
  - Why: The client did not specify how to handle a denied approval; handing it to a person without moving money or making promises avoids harm.

## What goes to a person

- **M14 (R11)** Hand the ticket to a person (status with_person) without issuing a refund or credit when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days (3 returns is inside; more than 3 triggers handover).
  - Rosa Mendes, head of customer operations, answer 12.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M15** If a duplicate return request arrives for an order or line that already has an open ticket or a completed refund, credit, exchange, or replacement, do not issue another refund or credit; add an internal note and hand the ticket to a person with status with_person.
  - **Our default. Nobody said this.**
  - Why: The client did not specify duplicate-ticket handling; handing over without moving money prevents double refunds.

## How the app writes

- **M16** Every reply to a customer must be plain and short, explicitly name the policy clause (such as R1 through R12) that the decision rests on, and end with the signature "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 16.1: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M17** Retry help desk calls when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 4.1: “The help desk sometimes returns 503, so retry.”
- **M18** Include an idempotency key on every money call (refunds, store credits, exchanges, replacements, and labels).
  - Sam Okoro, IT, answer 17.1: “Put an idempotency key on every money call.”
- **M19** Process approval.decided deliveries idempotently because the same approval decision can arrive more than once; never issue a second refund or credit if the decision was already applied.
  - Sam Okoro, IT, answer 17.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 18.2: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M20** Run in test mode only.
  - Sam Okoro, IT, answer 40.1: “Test mode only.”
- **M21** If help desk 503 retries are exhausted (after 3 retries) or a payments call fails or times out, stop without moving additional money, add an internal note if possible, and hand the ticket over to a person with status with_person.
  - **Our default. Nobody said this.**
  - Why: The client did not specify retry counts or fallback behavior on persistent service errors; stopping and handing to a person prevents partial or duplicate money movement.

## How success is measured

- **M22** Success is measured by closing at least 70% of routine return and refund tickets without a person touching them, with zero policy breaches and zero refunds that break the policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes, head of customer operations, answer 1.1: “At least 70% of routine tickets closed without a person, and zero policy breaches.”

## Services the app may use

- `helpdesk_get_ticket`: One ticket, as the customer wrote it, with its status.
- `helpdesk_reply`: Send the customer a reply.
- `helpdesk_note`: Add an internal note. The customer does not see it.
- `helpdesk_set_status`: Set a ticket to waiting_on_customer, with_person or solved.
- `helpdesk_customer_returns`: How many returns a customer made in the last N days.
- `payments_get_order`: One order: customer, gift flag, delivery date, shipping fee, open dispute and lines.
- `payments_find_orders`: The orders that belong to an email address.
- `payments_refund`: Refund part or all of a line to the original payment method, and optionally its shipping fee.
- `payments_credit`: Give store credit for a line to a customer. The amount is not checked against what was paid.
- `payments_exchange`: Exchange a line for another size, colour or item.
- `payments_replacement`: Send the same item again. Says so when it is out of stock, and then nothing is sent.
- `payments_label`: Make a return label, free or at the customer's cost.
- `teamchat_request_approval`: Ask a person to approve an amount. The decision arrives later as an approval.decided delivery.
- `teamchat_post`: Post a message to a channel.

## Said, but used by no statement

- 2.1 Tomás Reyes, finance lead: “I'm not sure I can help with that one.”
- 2.2 Tomás Reyes, finance lead: “Try asking me something more specific, or ask a colleague.”
