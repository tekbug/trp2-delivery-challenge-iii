# Halden Trail: the mold, version 1

Automates return and refund requests for Halden Trail's online outdoor gear store by checking orders, applying the returns policy, issuing refunds, store credit, replacements, or exchanges, asking customers for missing details, requesting team approvals when required, and escalating exceptions to support staff.

21 statements: 18 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming return or refund request (about 400 per week), look up the order, apply Halden Trail's returns policy, issue a refund, store credit, replacement, or exchange as eligible, ask the customer when required information is missing, and hand unusual cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - Tomás Reyes, finance lead, answer 6.3: “Refunds go to the original payment method.”
  - Ivy Chen, support team lead, answer 8.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 8.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 13.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 13.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 14.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 14.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 15.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 15.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 32.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 32.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M3 (R2)** Unused items in original condition returned from day 31 through day 60 after delivery (with delivery day as day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - Ivy Chen, support team lead, answer 13.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 13.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 13.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 16.1: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 16.2: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 32.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 32.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 32.4: “After day 60, no return unless it is defective.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement first; if the replacement is out of stock or the customer declines it, refund the item in full to the original payment method.
  - Ivy Chen, support team lead, answer 14.3: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 14.4: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen, support team lead, answer 28.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 28.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen, support team lead, answer 32.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 32.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - Ivy Chen, support team lead, answer 17.1: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When a return is due to Halden Trail's error (wrong item sent, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded. For all other returns, the original shipping fee is not refunded and an $8 return label fee is deducted once per return.
  - Tomás Reyes, finance lead, answer 6.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 6.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 19.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 19.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 29.3: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 29.4: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed what was actually paid for the returned items, minus any amount already refunded on them.
  - Tomás Reyes, finance lead, answer 20.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R8)** When an order is marked as a gift, the gift recipient receives store credit only, not a refund to the original payment method.
  - Ivy Chen, support team lead, answer 16.3: “R8: a gift recipient gets store credit only.”
- **M9 (R9)** Processing a return requires an order number or an email address that matches the order. If neither is provided or no matching order is found, ask the customer for the missing details, set the ticket to waiting_on_customer, and take no other action.
  - Ivy Chen, support team lead, answer 18.1: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 18.2: “Without either, ask the customer and take no other action.”
- **M12 (R12)** When a single part of a kit is returned, calculate its refund or credit amount as: kit price paid multiplied by the part's list price, divided by the sum of the list prices of all parts in the kit.
  - Ivy Chen, support team lead, answer 16.4: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
- **M13** When calculating a kit part refund under R12 results in fractional cents, round down to the nearest cent so the total never exceeds what was paid.
  - **Our default. Nobody said this.**
  - Why: Nobody specified rounding for R12; rounding down avoids ever over-refunding and stays within R6.

## What needs a person's approval

- **M10 (R10)** Any single refund or store credit strictly above $250 must wait for approval in the #refund-approvals team chat channel before any money or credit is issued. A refund or credit of $250.00 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 5.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 5.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 11.4: “Approvals go to #refund-approvals.”
  - Sam Okoro, IT, answer 12.1: “Approvals go to #refund-approvals.”
  - Tomás Reyes, finance lead, answer 29.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 29.2: “$250 exactly does not.”
  - Tomás Reyes, finance lead, answer 30.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 30.2: “$250 exactly does not.”
  - Tomás Reyes, finance lead, answer 34.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 34.2: “$250 exactly does not.”

## What goes to a person

- **M11 (R11)** Hand the ticket to a person (status with_person) without moving money when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days.
  - Rosa Mendes, head of customer operations, answer 3.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes, head of customer operations, answer 22.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M14** When a ticket is handed to a person (status with_person), add an internal note stating the reason and the policy clause, do not issue any refund, credit, replacement, or exchange, and do not promise an outcome to the customer.
  - **Our default. Nobody said this.**
  - Why: Nobody specified what actions to take on handover; adding an internal note and moving no money does the least harm.
- **M15** If an approval request in #refund-approvals is rejected, do not issue the refund or credit, add an internal note recording the rejection, and set the ticket status to with_person.
  - **Our default. Nobody said this.**
  - Why: Nobody specified what to do on a rejected approval; moving no money and handing the ticket to a person is the safest default.

## How the app writes

- **M16** Every customer reply must be plain and short, name the policy clause(s) the decision rests on, and sign off as "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 10.1: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M17** Run in test mode only.
  - Sam Okoro, IT, answer 11.1: “Test mode only.”
- **M18** Include an idempotency key on every money-moving call (refunds, store credits, replacements, exchanges, and labels) so duplicate executions cannot double-pay or double-issue.
  - Sam Okoro, IT, answer 11.2: “Put an idempotency key on every money call.”
  - Sam Okoro, IT, answer 24.1: “Put an idempotency key on every money call.”
- **M19** Approval decisions arrive as approval.decided deliveries and may be delivered more than once; handle duplicate approval.decided deliveries idempotently without repeating the refund, credit, or reply.
  - Sam Okoro, IT, answer 11.3: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 11.5: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
  - Sam Okoro, IT, answer 12.2: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
  - Sam Okoro, IT, answer 24.2: “Approval decisions can arrive twice.”
- **M20** The help desk service occasionally returns HTTP 503; retry failed help desk calls.
  - Sam Okoro, IT, answer 12.3: “The help desk sometimes returns 503, so retry.”
  - Sam Okoro, IT, answer 24.3: “The help desk sometimes returns 503, so retry.”

## How success is measured

- **M21** Success is measured by how many routine return and refund tickets close without human intervention, with zero refunds that violate the policy.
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
