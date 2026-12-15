# Halden Trail: the mold, version 1

Automate routine online return and refund requests for Halden Trail's customer operations team by checking orders, applying the returns policy, issuing refunds, store credit, exchanges, replacements, or return labels, and escalating exceptions or high-value payouts to staff.

20 statements: 17 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming return or refund request ticket (approximately 400 per week), look up the customer's order, apply Halden Trail's returns policy, issue a refund, store credit, exchange, replacement, or return label as appropriate, ask the customer when required information is missing, and hand non-routine cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - Ivy Chen, support team lead, answer 26.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 26.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M3 (R2)** Unused items returned from day 31 through day 60 after delivery (with the day of delivery as day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - Ivy Chen, support team lead, answer 26.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 26.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 26.4: “After day 60, no return unless it is defective.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement first; if the replacement is out of stock or declined by the customer, refund the item in full.
  - Ivy Chen, support team lead, answer 14.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 14.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - Ivy Chen, support team lead, answer 26.5: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), provide a free return label and refund the original shipping fee. Otherwise, do not refund the original shipping fee and deduct an $8 return label fee once per return.
  - Tomás Reyes, finance lead, answer 24.3: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 24.4: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed what was paid for the returned items, less anything already refunded on them.
  - Tomás Reyes, finance lead, answer 46.3: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - Ivy Chen, support team lead, answer 14.3: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient (on an order flagged as a gift) receives store credit only, not a refund to the original payment method.
  - Ivy Chen, support team lead, answer 26.6: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return request requires an order number or an email address that matches the order. Without either, ask the customer for it, set the ticket status to waiting_on_customer, and take no other action.
  - Ivy Chen, support team lead, answer 12.1: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 12.2: “Without either, ask the customer and take no other action.”

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit strictly above $250 must wait for approval in #refund-approvals before issuing money. An amount of $250 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 7.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 7.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 23.1: “Approvals go to #refund-approvals.”
- **M18** While a refund or credit over $250 waits for approval, set the ticket status to with_person, record the pending approval in an internal note, and do not promise the refund to the customer until approval is granted.
  - **Our default. Nobody said this.**
  - Why: No one specified the ticket status or customer message while waiting for approval; keeping it with_person and promising nothing avoids premature commitments.

## What goes to a person

- **M12 (R11)** Hand the ticket to a person (set status to with_person and take no automated money action) when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.
  - Rosa Mendes, head of customer operations, answer 13.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M19** When an approval in #refund-approvals is denied, move no money, add an internal note with the denial, and leave the ticket with_person for staff to follow up.
  - **Our default. Nobody said this.**
  - Why: No one specified what to do on denial; moving no money and leaving the response to a person does the least harm.
- **M20** If a help desk or payment call still fails after retries, stop without issuing further money calls, add an internal note with the error, and set the ticket status to with_person.
  - **Our default. Nobody said this.**
  - Why: No one specified retry limits or failure fallback; stopping and handing to a person prevents duplicate payouts or lost tickets.

## How the app writes

- **M13** Customer replies must be plain and short, state which policy clause the decision rests on, and sign off with "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 21.3: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M14** Retry help desk calls when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 4.1: “The help desk sometimes returns 503, so retry.”
- **M15** Include an idempotency key on every money call to prevent duplicate refunds, credits, exchanges, replacements, or labels.
  - Sam Okoro, IT, answer 20.1: “Put an idempotency key on every money call.”
- **M16** Approval decisions arrive as approval.decided deliveries and can arrive more than once; process each decision idempotently so a duplicate delivery does not trigger a second payout or reply.
  - Sam Okoro, IT, answer 20.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 23.2: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”

## How success is measured

- **M17** Success is closing at least 70% of routine tickets without a person touching them, with zero refunds or credits that breach the policy.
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
