# Halden Trail: the mold, version 1

Automate return and refund request handling for Halden Trail's online outdoor gear store by checking orders, applying the returns policy, issuing eligible refunds, store credits, exchanges, or replacements, requesting missing information from customers, and routing exceptions or high-value refunds to the team.

21 statements: 18 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming return and refund request (about 400 per week), look up the order, apply the returns policy, issue a refund, store credit, exchange, or replacement when eligible, ask the customer when required information is missing, and hand over non-routine cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R9)** A return requires an order number or an email address that matches the order. If neither is present or no matching order is found, ask the customer for it, set the ticket status to waiting_on_customer, and take no other action.
  - Ivy Chen, support team lead, answer 13.10: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 13.11: “Without either, ask the customer and take no other action.”
- **M4 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. Delivery day is day 0, so day 30 is inside the window and day 31 is outside.
  - Ivy Chen, support team lead, answer 10.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 10.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Tomás Reyes, finance lead, answer 37.1: “Refunds go to the original payment method.”
- **M5 (R2)** Unused items in original condition returned from day 31 through day 60 after delivery (inclusive, with delivery day as day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - Ivy Chen, support team lead, answer 10.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 13.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 13.4: “After day 60, no return unless it is defective.”
- **M6 (R3)** An item that is defective in normal use is covered for 1 year from the delivery date, whether worn or not. Offer a replacement first; if the replacement is out of stock or the customer declines it, refund the item in full to the original payment method.
  - Ivy Chen, support team lead, answer 9.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 9.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Tomás Reyes, finance lead, answer 37.1: “Refunds go to the original payment method.”
- **M7 (R4)** Final-sale items cannot be returned unless they are defective (in which case R3 applies).
  - Ivy Chen, support team lead, answer 13.7: “R4: final-sale items cannot be returned unless defective.”
- **M8 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), provide a free return label and refund the original shipping fee. Otherwise, do not refund the original shipping fee and deduct an $8 return label fee once per return.
  - Tomás Reyes, finance lead, answer 24.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 24.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M9 (R6)** A refund or store credit must never exceed what was paid for the returned items, minus any amount already refunded on those items.
  - Tomás Reyes, finance lead, answer 17.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M10 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - Ivy Chen, support team lead, answer 13.8: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M11 (R8)** A gift recipient (orders flagged as gifts) receives store credit only, not a refund to the original payment method.
  - Ivy Chen, support team lead, answer 13.9: “R8: a gift recipient gets store credit only.”
- **M12 (R12)** A returned part of a kit or bundle is refunded at: kit price multiplied by the returned part's list price, divided by the sum of the list prices of all parts in the kit.
  - Ivy Chen, support team lead, answer 14.3: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”

## What needs a person's approval

- **M13 (R10)** Any single refund or store credit strictly above $250 must wait for human approval in #refund-approvals before money or credit is issued. An amount of $250 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 8.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 8.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 18.3: “Approvals go to #refund-approvals.”

## What goes to a person

- **M3 (R11)** Always hand the ticket to a person (set status to with_person and add an internal note) without taking automated money or return actions when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days (3 returns is inside the limit; more than 3 is handed over).
  - Rosa Mendes, head of customer operations, answer 15.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M19** If an item is used or worn and not defective, or if the customer's request is unclear or contradicts the order record, do not issue a refund, credit, or exchange automatically; hand the ticket to a person (status with_person) with an internal note.
  - **Our default. Nobody said this.**
  - Why: R1 and R2 apply only to unused items and R3 applies only to defective items; handing non-defective worn items or unclear requests to a person avoids moving money or wrongly refusing a customer.
- **M20** When an approval.decided delivery rejects a refund or credit request, do not issue any money or credit; set the ticket status to with_person and add an internal note so a person can follow up with the customer.
  - **Our default. Nobody said this.**
  - Why: No automated rejection message or fallback was specified; handing a rejected approval to a person ensures no money moves and a human handles the customer communication.

## How the app writes

- **M14** Every decision communicated to the customer or recorded internally must state which part of the returns policy (such as R1 through R12) it rests on.
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”

## Systems and events

- **M15** Retry help desk calls when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 4.1: “The help desk sometimes returns 503, so retry.”
- **M16** Include an idempotency key on every money call (such as refunds and store credits) to prevent duplicate payouts.
  - Sam Okoro, IT, answer 18.1: “Put an idempotency key on every money call.”
- **M17** Approval requests are sent to #refund-approvals and decisions arrive asynchronously as approval.decided deliveries, which can be delivered more than once; handle duplicate approval.decided deliveries idempotently so an approval is never applied twice.
  - Sam Okoro, IT, answer 18.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 18.3: “Approvals go to #refund-approvals.”
  - Sam Okoro, IT, answer 18.4: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M21** When a ticket is waiting on a customer reply (such as missing order details under R9 or choosing between replacement and refund under R3), set the ticket status to waiting_on_customer. When a ticket is fully handled, set its status to solved. When a ticket is handed to a person or a service call still fails after retries, set its status to with_person and add an internal note without moving money.
  - **Our default. Nobody said this.**
  - Why: Ticket statuses and persistent failure handling were not specified; using the helpdesk statuses consistently and escalating persistent failures to a person prevents lost tickets and unintended payouts.

## How success is measured

- **M18** Success is measured by closing at least 70% of routine tickets without a person touching them, with zero refunds that breach the policy.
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
