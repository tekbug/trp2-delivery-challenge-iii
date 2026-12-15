# Halden Trail: the mold, version 1

An automated returns and refunds assistant for Halden Trail's customer operations team that processes incoming outdoor gear return requests, applies the returns policy, issues refunds, store credits, replacements, exchanges, or return labels, requests missing information from customers, routes high-value refunds for approval, and hands off complex or sensitive cases to support staff.

22 statements: 19 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming return or refund ticket, look up the matching order, apply Halden Trail's returns policy, issue a refund, store credit, replacement, exchange, or return label as appropriate, ask the customer when required information is missing, and hand non-routine cases to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - policy_read returns-policy, answer 1.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Tomás Reyes, finance lead, answer 28.1: “Refunds go to the original payment method.”
  - Ivy Chen, support team lead, answer 31.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 31.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M3 (R2)** Unused items returned on day 31 to day 60 after delivery (with the day of delivery as day 0) receive store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - policy_read returns-policy, answer 1.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns-policy, answer 1.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 31.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 31.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 31.4: “After day 60, no return unless it is defective.”
- **M4 (R3)** An item that is defective in normal use is covered for 1 year from delivery, whether worn or not. Offer a replacement first; if the replacement is out of stock or declined by the customer, refund the item in full.
  - policy_read returns-policy, answer 1.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns-policy, answer 1.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen, support team lead, answer 13.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 13.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - policy_read returns-policy, answer 1.7: “R4: final-sale items cannot be returned unless defective.”
  - Ivy Chen, support team lead, answer 32.3: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When a return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return shipping label is free and the original shipping fee is refunded. Otherwise, the original shipping fee is not refunded and an $8 return label fee is deducted once per return.
  - policy_read returns-policy, answer 1.8: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns-policy, answer 1.9: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 8.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 8.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed what was paid for the returned items, less anything already refunded on them.
  - policy_read returns-policy, answer 1.10: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Tomás Reyes, finance lead, answer 9.1: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - policy_read returns-policy, answer 1.11: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
  - Ivy Chen, support team lead, answer 12.1: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, never a refund to the original payment method.
  - policy_read returns-policy, answer 1.12: “R8: a gift recipient gets store credit only.”
  - Ivy Chen, support team lead, answer 32.4: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. Without either, ask the customer for that information, set the ticket to waiting_on_customer, and take no other action.
  - policy_read returns-policy, answer 1.13: “R9: a return needs an order number or an email that matches the order.”
  - policy_read returns-policy, answer 1.14: “Without either, ask the customer and take no other action.”
  - Ivy Chen, support team lead, answer 12.2: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 12.3: “Without either, ask the customer and take no other action.”
- **M13 (R12)** A returned kit part is refunded at kit price multiplied by the part's list price, divided by the sum of the kit's list prices.
  - policy_read returns-policy, answer 1.18: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
  - Ivy Chen, support team lead, answer 12.4: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
- **M21** Apply the 15% missing-parts deduction (R7) to each affected item before subtracting the single $8 return label fee (R5) once per return, and round final currency amounts to the nearest cent.
  - **Our default. Nobody said this.**
  - Why: The client did not specify the order of deductions or rounding; applying item-level deductions before the per-return fee and rounding to the nearest cent is standard and avoids over-refunding.

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit strictly above $250 must wait for approval in #refund-approvals before any refund or credit is issued. A refund or credit of $250.00 exactly does not require approval. Decisions arrive as approval.decided events.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns-policy, answer 1.15: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns-policy, answer 1.16: “$250 exactly does not.”
  - Tomás Reyes, finance lead, answer 14.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 14.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 18.5: “Approvals go to #refund-approvals.”
  - Sam Okoro, IT, answer 18.6: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M20** While an approval request over $250 is pending in #refund-approvals, move no money, inform the customer that the request is under review without promising approval, and keep the ticket open. If the approval is denied, move no money and hand the ticket to a person (with_person) with an internal note.
  - **Our default. Nobody said this.**
  - Why: The client did not specify pending or denial behavior; holding funds and handing denials to a person prevents unauthorized payouts or incorrect refusals.

## What goes to a person

- **M12 (R11)** Hand the ticket to a person (set status to with_person and add an internal note) when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days (3 returns is within the limit; more than 3 triggers handover).
  - policy_read returns-policy, answer 1.17: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes, head of customer operations, answer 6.2: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M22** If the delivery date is missing from the order record, if a claimed item is not on the order, or if a request falls outside the written policy rules (such as an exchange with a price difference), move no money and hand the ticket to a person (with_person) with an internal note.
  - **Our default. Nobody said this.**
  - Why: The client did not specify how to handle missing delivery dates, mismatched items, or price-difference exchanges; handing these to a person avoids violating return windows or pricing rules.

## How the app writes

- **M14** Customer replies must be plain and short, explicitly name the policy clause(s) the decision rests on, and be signed "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 20.1: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M15** Retry helpdesk requests when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 5.1: “The help desk sometimes returns 503, so retry.”
- **M16** Include an idempotency key on every money call to prevent duplicate refunds or credits.
  - Sam Okoro, IT, answer 17.1: “Put an idempotency key on every money call.”
- **M17** Handle duplicate approval.decided events idempotently so that a decision arriving more than once does not trigger duplicate payouts or replies.
  - Sam Okoro, IT, answer 17.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 18.6: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M18** Operate in test mode only against the practice copy of the services, which includes sample records such as ticket T-E1, order HT-101, and kit order HT-109.
  - Sam Okoro, IT, answer 18.1: “The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101.”
  - Sam Okoro, IT, answer 18.2: “Order HT-109 is a kit.”
  - Sam Okoro, IT, answer 21.3: “Test mode only.”

## How success is measured

- **M19** Close at least 70% of routine tickets without a person touching them, with zero refunds or credits that breach the policy.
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
