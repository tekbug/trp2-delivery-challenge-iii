# Halden Trail: the mold, version 1

Automates return and refund ticket handling for Halden Trail's online outdoor gear store, serving customers and the customer operations team by applying the returns policy, processing routine refunds, credits, exchanges, and replacements, requesting approvals when needed, and handing complex cases to support staff.

23 statements: 19 said by the client, 4 our own defaults.

## What the app does

- **M1** Read each incoming return or refund request (about 400 per week), look up the order, apply the returns policy, issue a refund, store credit, exchange, replacement, or return label as appropriate, ask the customer when required information is missing, and hand non-routine cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”
- **M20** When a customer requests a return in the day 31 to day 60 window (R2) without specifying whether they want store credit or an exchange, ask the customer which they prefer, cite R2, set the ticket to waiting_on_customer, and do not issue credit or an exchange until they reply.
  - **Our default. Nobody said this.**
  - Why: Asking the customer avoids issuing store credit or an exchange the customer did not choose.

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - Ivy Chen, support team lead, answer 34.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 34.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M3 (R2)** Unused items returned from day 31 through day 60 after delivery (with delivery day as day 0) receive store credit or an exchange, not a refund. After day 60, no return is accepted unless the item is defective.
  - Ivy Chen, support team lead, answer 37.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 37.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 34.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement first; if the replacement is out of stock or the customer declines it, refund the item in full.
  - Ivy Chen, support team lead, answer 38.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 38.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - Ivy Chen, support team lead, answer 39.1: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded. Otherwise, the original shipping fee is not refunded and an $8 return label fee is deducted once per return.
  - Tomás Reyes, finance lead, answer 8.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 8.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed what was paid for the returned items, minus any amount already refunded on those items.
  - Tomás Reyes, finance lead, answer 8.3: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - Ivy Chen, support team lead, answer 40.2: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, never a refund to the original payment method.
  - Ivy Chen, support team lead, answer 41.1: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. If neither is provided, ask the customer for it, set the ticket to waiting_on_customer, and take no other action.
  - Ivy Chen, support team lead, answer 34.3: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 34.4: “Without either, ask the customer and take no other action.”
- **M23 (R12)** When a single part of a kit is returned, refund it at kit price multiplied by the part's list price divided by the sum of the kit's list prices.
  - Ivy Chen, support team lead, answer 55.1: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit strictly above $250 must wait for approval in the #refund-approvals team chat channel before any money or credit is issued. An amount of exactly $250 does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 7.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 7.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 28.2: “Approvals go to #refund-approvals.”

## What goes to a person

- **M12 (R11)** Hand the ticket to a person whenever there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days.
  - Rosa Mendes, head of customer operations, answer 5.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M19** If an approval requested under R10 is denied in #refund-approvals, do not issue the refund or credit; add an internal note recording the denial and set the ticket status to with_person.
  - **Our default. Nobody said this.**
  - Why: Moving no money and handing a denied approval to a person avoids making an unapproved rejection or payout.
- **M21** When handing a ticket to a person, set the ticket status to with_person, add an internal note explaining the reason and relevant policy clause, and move no money.
  - **Our default. Nobody said this.**
  - Why: Setting with_person and adding an internal note gives support staff full context without exposing internal notes or moving money.

## How the app writes

- **M13** Every decision and customer reply must be plain and short, state which policy clause it rests on, and be signed "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 44.1: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M14** Run in test mode only.
  - Sam Okoro, IT, answer 28.1: “Test mode only.”
- **M15** Include an idempotency key on every money call (refunds, credits, exchanges, replacements, labels) so duplicate processing never moves money twice.
  - Sam Okoro, IT, answer 19.1: “Put an idempotency key on every money call.”
- **M16** Approval decisions arrive as approval.decided deliveries and may be delivered more than once; handle duplicate deliveries idempotently so an approval is never acted on twice.
  - Sam Okoro, IT, answer 19.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 28.3: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M17** Retry requests to the help desk when it returns a 503 error.
  - Sam Okoro, IT, answer 4.1: “The help desk sometimes returns 503, so retry.”
- **M22** If help desk 503 errors persist after 3 retries, stop retrying, move no money, and leave the ticket for a person to handle.
  - **Our default. Nobody said this.**
  - Why: Capping retries prevents infinite loops and avoids taking financial actions when the help desk is unavailable.

## How success is measured

- **M18** At least 70% of routine tickets close without a person touching them, with zero refunds or actions that break the returns policy.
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
