# Halden Trail: the mold, version 1

Automate handling of Halden Trail's online outdoor gear return and refund requests by checking orders, applying the returns policy, issuing eligible refunds, credits, exchanges, or replacements, asking customers for missing details, routing high-value payouts for chat approval, and handing unusual cases to the support team.

22 statements: 18 said by the client, 4 our own defaults.

## What the app does

- **M1** Read each incoming return or refund ticket, look up the customer's order, apply Halden Trail's returns policy, issue a refund, store credit, exchange, or replacement when eligible, ask the customer when required information is missing, and hand unusual cases to a person.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”
- **M21** When a customer is eligible for store credit or an exchange under R2 (day 31 to day 60) and has not stated which they want (or asked for a refund), reply citing R2 to offer store credit or an exchange, set the ticket to waiting_on_customer, and take no money-moving action until they choose.
  - **Our default. Nobody said this.**
  - Why: Nobody specified who chooses between store credit and an exchange under R2; asking the customer and waiting avoids issuing the wrong remedy.

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - Ivy Chen, support team lead, answer 23.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 23.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Tomás Reyes, finance lead, answer 20.3: “Refunds go to the original payment method.”
- **M3 (R2)** Unused items returned from day 31 through day 60 after delivery (with delivery day as day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - Ivy Chen, support team lead, answer 21.1: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 21.2: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 23.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from the delivery date, whether worn or not. Offer a replacement first; if the replacement is out of stock or declined by the customer, refund the item in full to the original payment method.
  - Ivy Chen, support team lead, answer 14.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 14.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Tomás Reyes, finance lead, answer 20.3: “Refunds go to the original payment method.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - Ivy Chen, support team lead, answer 22.1: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded. For all other returns, the original shipping fee is not refunded and an $8 return label fee is deducted once per return.
  - Tomás Reyes, finance lead, answer 18.3: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 18.4: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed what was paid for the returned items, minus any amount already refunded on those items.
  - Tomás Reyes, finance lead, answer 4.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - Ivy Chen, support team lead, answer 23.6: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, never a refund to the original payment method.
  - Ivy Chen, support team lead, answer 15.1: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires either an order number or an email address that matches the order. If neither is available, ask the customer for it and take no other action.
  - Ivy Chen, support team lead, answer 10.1: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 10.2: “Without either, ask the customer and take no other action.”
- **M13 (R12)** A returned part of a kit is refunded at: kit price multiplied by the part's list price, divided by the sum of the list prices of all parts in the kit.
  - Ivy Chen, support team lead, answer 10.3: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
- **M20** When multiple calculations apply to a return (R12 kit-part proportion, R7 15% missing-parts deduction, and R5 $8 label fee), compute each item's eligible amount first (applying R12 and R7), deduct the $8 label fee once from the return total, and round down to the nearest cent so the payout never exceeds what is allowed under R6.
  - **Our default. Nobody said this.**
  - Why: Nobody specified rounding or the order of the 15% deduction and $8 label fee; applying item-level rules before the per-return fee and rounding down prevents over-refunding.

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit strictly above $250 must wait for approval in the #refund-approvals team chat channel before any money or credit is issued. An amount of $250.00 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - Tomás Reyes, finance lead, answer 2.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 2.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 12.3: “Approvals go to #refund-approvals.”
- **M19** While a refund or credit is waiting for approval in #refund-approvals, set the ticket status to with_person, do not move money or promise approval to the customer, and only complete the payout after an approved approval.decided delivery arrives. If the approval is denied, hand the ticket to a person without moving money.
  - **Our default. Nobody said this.**
  - Why: Nobody specified ticket status, customer messaging, or denial handling while waiting for approval; keeping the ticket with a person and moving no money avoids premature payouts or broken promises.

## What goes to a person

- **M12 (R11)** Hand the ticket to a person whenever there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days.
  - Rosa Mendes, head of customer operations, answer 1.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M22** If a helpdesk 503 error or another service error persists after retries, stop retrying, move no money, add an internal note if possible, and hand the ticket to a person.
  - **Our default. Nobody said this.**
  - Why: Nobody specified retry limits or fallback behavior when a service keeps failing; stopping without moving money and handing to a person prevents silent failures or duplicate actions.

## How the app writes

- **M14** Customer replies must be plain and short, explicitly name the policy clause(s) the decision rests on, and end with the signature "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 9.1: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M15** Include an idempotency key on every money-moving call (refunds, credits, exchanges, replacements, and paid labels) so duplicate requests cannot issue duplicate payouts.
  - Sam Okoro, IT, answer 12.1: “Put an idempotency key on every money call.”
- **M16** Approval requests are sent to #refund-approvals and decisions arrive asynchronously as approval.decided deliveries. Because approval.decided deliveries can arrive more than once, process each decision idempotently so a duplicate delivery never triggers a second refund or credit.
  - Sam Okoro, IT, answer 12.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 12.3: “Approvals go to #refund-approvals.”
  - Sam Okoro, IT, answer 12.4: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M17** Retry helpdesk calls when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 12.5: “The help desk sometimes returns 503, so retry.”

## How success is measured

- **M18** Success is measured by the number of routine return and refund tickets closed without a human touching them, with zero refunds that violate the policy.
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

- 3.1 Rosa Mendes, head of customer operations: “I'm not sure I can help with that one.”
- 3.2 Rosa Mendes, head of customer operations: “Try asking me something more specific, or ask a colleague.”
- 26.1 Sam Okoro, IT: “Test mode only.”
