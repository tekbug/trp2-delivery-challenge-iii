# Halden Trail: the mold, version 1

Handle online outdoor gear return and refund requests for Halden Trail by checking orders, applying the returns policy, issuing refunds, store credit, exchanges, or replacements, requesting missing information from customers, seeking team approval above the limit, and handing edge cases to support staff.

20 statements: 17 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming return and refund request (roughly 400 per week), look up the order, apply the returns policy, issue a refund, store credit, exchange, or replacement when eligible, ask the customer when required information is missing, and hand off edge cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”
- **M19** If a customer's email matches multiple orders or the item they describe does not match the order number they gave, ask the customer to clarify which order or item they mean, set the ticket to waiting_on_customer, and take no money action.
  - **Our default. Nobody said this.**
  - Why: Nobody specified how to handle ambiguous order or item matches; asking the customer and moving no money avoids refunding the wrong order.

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - Ivy Chen, support team lead, answer 7.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 7.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Tomás Reyes, finance lead, answer 6.3: “Refunds go to the original payment method.”
- **M3 (R2)** Unused items returned from day 31 through day 60 after delivery (where delivery day is day 0) receive store credit or an exchange, not a refund. After day 60, no return is accepted unless the item is defective.
  - Ivy Chen, support team lead, answer 9.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 9.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 7.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement first; if the replacement is out of stock or the customer declines it, refund the item in full.
  - Ivy Chen, support team lead, answer 9.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 9.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - Ivy Chen, support team lead, answer 9.7: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When a return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return. Refunds go to the original payment method.
  - Tomás Reyes, finance lead, answer 6.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 6.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 6.3: “Refunds go to the original payment method.”
- **M7 (R6)** A refund or store credit must never exceed what was paid for the returned items, minus any amount already refunded or credited on those items.
  - Tomás Reyes, finance lead, answer 3.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - Ivy Chen, support team lead, answer 9.8: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, not a refund to the original payment method.
  - Ivy Chen, support team lead, answer 9.9: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. Without either, ask the customer for it, set the ticket to waiting_on_customer, and take no other action.
  - Ivy Chen, support team lead, answer 7.3: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 7.4: “Without either, ask the customer and take no other action.”

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit strictly above $250 must wait for approval in the #refund-approvals team chat channel before money or credit is issued. An amount of exactly $250 does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 2.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 2.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 16.3: “Approvals go to #refund-approvals.”

## What goes to a person

- **M12 (R11)** Hand the ticket to a person (set status to with_person and take no money action) when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days.
  - Rosa Mendes, head of customer operations, answer 23.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M18** If an approval request in #refund-approvals is denied, do not issue the refund or credit, add an internal note recording the denial, and hand the ticket to a person (with_person) without promising an outcome to the customer.
  - **Our default. Nobody said this.**
  - Why: Nobody specified what to do when an approval is denied; moving no money and handing to a person does the least harm.

## How the app writes

- **M13** Customer replies must be plain and short, name the policy clause the decision rests on, and be signed "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 35.1: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M14** Include an idempotency key on every money call (refund, credit, exchange, replacement, label).
  - Sam Okoro, IT, answer 16.1: “Put an idempotency key on every money call.”
- **M15** Approval decisions arrive as approval.decided deliveries and may arrive more than once; handle duplicate deliveries idempotently so no refund or credit is issued twice.
  - Sam Okoro, IT, answer 16.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 16.4: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M16** Retry helpdesk requests when the helpdesk service returns HTTP 503.
  - Sam Okoro, IT, answer 16.5: “The help desk sometimes returns 503, so retry.”
- **M20** If a payments or helpdesk call continues to fail after retries, do not promise a refund or credit to the customer, add an internal note with the failure details if possible, and hand the ticket to a person (with_person).
  - **Our default. Nobody said this.**
  - Why: Nobody specified fallback behavior after exhausted retries; leaving it to a person without making promises avoids broken commitments or duplicate payouts.

## How success is measured

- **M17** Success is measured by how many routine tickets close without the support team touching them, with zero refunds that break the policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”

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

- 1.1 Rosa Mendes, head of customer operations: “I'm not sure I can help with that one.”
- 1.2 Rosa Mendes, head of customer operations: “Try asking me something more specific, or ask a colleague.”
