# Halden Trail: the mold, version 1

Automates return and refund ticket handling for Halden Trail's online outdoor gear store, checking orders against the returns policy, issuing eligible refunds, store credits, replacements, exchanges, or return labels, asking customers for missing information, requesting team approval for high-value amounts, and handing complex or sensitive cases to support staff.

23 statements: 19 said by the client, 4 our own defaults.

## What the app does

- **M1** Read each incoming return or refund request (about 400 per week), look up the corresponding order, apply the Halden Trail returns policy, issue a refund, store credit, replacement, or exchange when eligible, ask the customer when required information is missing, and hand non-routine cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”
- **M21** Under R2 (day 31 to day 60), if the customer has not stated whether they want store credit or an exchange, ask the customer to choose, set the ticket status to waiting_on_customer, and do not issue credit or an exchange until they reply.
  - **Our default. Nobody said this.**
  - Why: Nobody specified a default between store credit and exchange; asking the customer avoids issuing the wrong remedy.

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. Delivery day is day 0, so day 30 is inside the window and day 31 is outside.
  - policy_read returns-policy, answer 1.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 16.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 16.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Tomás Reyes, finance lead, answer 23.3: “Refunds go to the original payment method.”
- **M3 (R2)** Unused items returned from day 31 through day 60 after delivery (with delivery day as day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - policy_read returns-policy, answer 1.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns-policy, answer 1.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 20.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 20.4: “After day 60, no return unless it is defective.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement of the same item first; if the replacement is out of stock or the customer declines it, refund the item in full.
  - policy_read returns-policy, answer 1.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns-policy, answer 1.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - policy_read returns-policy, answer 1.7: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When a return is Halden Trail's error (wrong item, damaged on arrival, or defective), provide a free return shipping label and refund the original shipping fee. Otherwise, do not refund the original shipping fee and deduct an $8 return label fee once per return.
  - policy_read returns-policy, answer 1.8: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns-policy, answer 1.9: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 8.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 8.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed the amount actually paid for the returned items, minus any amount already refunded on them.
  - policy_read returns-policy, answer 1.10: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Tomás Reyes, finance lead, answer 9.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - policy_read returns-policy, answer 1.11: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, never a cash refund.
  - policy_read returns-policy, answer 1.12: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return request must include an order number or an email address that matches the order. If neither is provided, ask the customer for it, set the ticket to waiting on customer, and take no other action.
  - policy_read returns-policy, answer 1.13: “R9: a return needs an order number or an email that matches the order.”
  - policy_read returns-policy, answer 1.14: “Without either, ask the customer and take no other action.”
  - Ivy Chen, support team lead, answer 16.3: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 16.4: “Without either, ask the customer and take no other action.”
- **M13 (R12)** A returned part of a multi-part kit is refunded at: kit price paid multiplied by the part's list price, divided by the sum of the list prices of all parts in the kit.
  - policy_read returns-policy, answer 1.18: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit strictly above $250 must wait for approval in the #refund-approvals team chat channel before money or credit is issued. An amount of exactly $250 does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns-policy, answer 1.15: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns-policy, answer 1.16: “$250 exactly does not.”
  - Sam Okoro, IT, answer 18.3: “Approvals go to #refund-approvals.”
  - Tomás Reyes, finance lead, answer 43.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 43.2: “$250 exactly does not.”

## What goes to a person

- **M12 (R11)** Hand the ticket to a person when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days (3 returns exactly stays automated).
  - policy_read returns-policy, answer 1.17: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes, head of customer operations, answer 6.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M20** If the delivery date needed to evaluate the 30-day, 60-day, or 1-year window is missing from both the order record and the ticket, do not move money or promise an outcome; hand the ticket to a person.
  - **Our default. Nobody said this.**
  - Why: No stakeholder specified a fallback date when delivery date is absent; handing to a person avoids policy breaches.
- **M22** When an approval.decided event rejects an over-$250 request, do not issue the refund or credit; add an internal note recording the rejection and set the ticket status to with_person.
  - **Our default. Nobody said this.**
  - Why: The client did not specify what to tell the customer on a rejected approval; handing to a person avoids making an unapproved promise.
- **M23** Whenever handing a ticket to a person, set the ticket status to with_person and add an internal note explaining the reason and the relevant policy clause.
  - **Our default. Nobody said this.**
  - Why: Provides clear hand-off state and context for support staff without exposing internal details to the customer.

## How the app writes

- **M14** Every customer reply must be plain and short, state the specific policy clause (such as R1 through R12) that the decision rests on, and end with the signature "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 16.5: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M15** Retry helpdesk calls when the helpdesk service returns HTTP 503.
  - Sam Okoro, IT, answer 5.1: “The help desk sometimes returns 503, so retry.”
- **M16** Include an idempotency key on every money-moving call (refunds and store credits).
  - Sam Okoro, IT, answer 18.1: “Put an idempotency key on every money call.”
- **M17** Handle approval.decided events idempotently because the same approval decision may be delivered more than once.
  - Sam Okoro, IT, answer 18.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 18.4: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M18** The practice/test environment contains sample records (such as ticket T-E1, order HT-101, and kit order HT-109) for test mode only.
  - Sam Okoro, IT, answer 19.1: “The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101.”
  - Sam Okoro, IT, answer 19.2: “Order HT-109 is a kit.”
  - Sam Okoro, IT, answer 41.3: “Test mode only.”

## How success is measured

- **M19** Close at least 70% of routine return and refund tickets without human intervention, with zero refunds or credits that violate the returns policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes, head of customer operations, answer 2.1: “At least 70% of routine tickets closed without a person, and zero policy breaches.”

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

- 3.1 Tomás Reyes, finance lead: “I'm not sure I can help with that one.”
- 3.2 Tomás Reyes, finance lead: “Try asking me something more specific, or ask a colleague.”
