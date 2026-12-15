# Halden Trail: the mold, version 1

Automate routine return and refund requests for Halden Trail's online outdoor gear store by checking orders, applying the returns policy, processing eligible refunds, credits, exchanges, or replacements, requesting missing information from customers, seeking team chat approval over the limit, and handing complex or high-risk tickets to the support team.

21 statements: 19 said by the client, 2 our own defaults.

## What the app does

- **M1** Read each incoming return or refund ticket, look up the matching order, apply the returns policy, issue eligible refunds, store credits, exchanges, replacements, and return labels, ask the customer when required information is missing, request approval in team chat when required, and hand exceptional tickets to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery receive a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside the window and day 31 is outside.
  - policy_read returns-policy, answer 1.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
  - Ivy Chen, support team lead, answer 16.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen, support team lead, answer 16.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M3 (R2)** Unused items in original condition returned on day 31 through day 60 after delivery receive store credit or an exchange (customer's choice), not a refund. After day 60, no return is allowed unless the item is defective.
  - policy_read returns-policy, answer 1.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns-policy, answer 1.4: “After day 60, no return unless it is defective.”
  - Ivy Chen, support team lead, answer 23.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen, support team lead, answer 23.4: “After day 60, no return unless it is defective.”
- **M4 (R3)** An item defective in normal use (within 1 year of delivery, whether worn or not) or damaged on arrival is handled by sending a replacement of the same item first and telling the customer how to decline; if the replacement is out of stock or declined, refund the item in full.
  - policy_read returns-policy, answer 1.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns-policy, answer 1.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen, support team lead, answer 14.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 14.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective.
  - policy_read returns-policy, answer 1.7: “R4: final-sale items cannot be returned unless defective.”
  - Ivy Chen, support team lead, answer 28.3: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return shipping label is free and the original shipping fee is refunded. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return.
  - policy_read returns-policy, answer 1.8: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns-policy, answer 1.9: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes, finance lead, answer 9.1: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes, finance lead, answer 9.2: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit must never exceed what was paid for the returned items, less anything already refunded on them.
  - policy_read returns-policy, answer 1.10: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Tomás Reyes, finance lead, answer 9.3: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - policy_read returns-policy, answer 1.11: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient receives store credit only, never a refund to the original payment method.
  - policy_read returns-policy, answer 1.12: “R8: a gift recipient gets store credit only.”
  - Ivy Chen, support team lead, answer 27.3: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. Without either, ask the customer for it, set the ticket to waiting_on_customer, and take no other action.
  - policy_read returns-policy, answer 1.13: “R9: a return needs an order number or an email that matches the order.”
  - policy_read returns-policy, answer 1.14: “Without either, ask the customer and take no other action.”
  - Ivy Chen, support team lead, answer 17.3: “R9: a return needs an order number or an email that matches the order.”
  - Ivy Chen, support team lead, answer 17.4: “Without either, ask the customer and take no other action.”
- **M11 (R12)** A returned kit part is refunded or credited at kit price × part list price ÷ the sum of the kit's list prices.
  - policy_read returns-policy, answer 1.18: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
  - Ivy Chen, support team lead, answer 29.3: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”

## What needs a person's approval

- **M12 (R10)** Any single refund or store credit above $250 must wait for approval in #refund-approvals before money or credit is issued. An amount of $250 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns-policy, answer 1.15: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns-policy, answer 1.16: “$250 exactly does not.”
  - Tomás Reyes, finance lead, answer 15.1: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes, finance lead, answer 15.2: “$250 exactly does not.”
  - Sam Okoro, IT, answer 20.4: “Approvals go to #refund-approvals.”

## What goes to a person

- **M13 (R11)** Hand the ticket over to a person (status with_person) without moving money when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.
  - policy_read returns-policy, answer 1.17: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes, head of customer operations, answer 12.1: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M14** When a customer reports receiving the wrong item, hand the ticket over to a person without moving money or issuing a replacement.
  - **Our default. Nobody said this.**
  - Why: R5 states that a wrong item is our error (free label and refunded shipping), but no rule specifies whether to send a replacement first or refund directly. Handing over avoids moving money or promising an unapproved outcome.
- **M15** If an approval request in #refund-approvals is declined, do not issue the refund or store credit; hand the ticket over to a person.
  - **Our default. Nobody said this.**
  - Why: No rule states whether a declined approval should result in an outright refusal or an alternative offer like store credit. Handing over avoids moving money or making an unapproved promise.

## How the app writes

- **M16** Customer-facing replies must be plain and short, name the policy clause the decision rests on, and be signed 'Halden Trail Support'.
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 14.3: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M17** Retry help desk service calls when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 5.1: “The help desk sometimes returns 503, so retry.”
- **M18** Include an idempotency key on every money call.
  - Sam Okoro, IT, answer 18.1: “Put an idempotency key on every money call.”
- **M19** Approval decisions arrive as approval.decided events and may be delivered more than once; handle duplicate deliveries idempotently without repeating actions.
  - Sam Okoro, IT, answer 18.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 20.5: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M20** Run in test mode only against the practice copy of the services (which includes sample data such as ticket T-E1, order HT-101, and kit order HT-109).
  - Sam Okoro, IT, answer 20.1: “The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101.”
  - Sam Okoro, IT, answer 20.2: “Order HT-109 is a kit.”
  - Sam Okoro, IT, answer 20.3: “Test mode only.”

## How success is measured

- **M21** At least 70% of routine tickets close without a person touching them, with zero refunds or actions that break the returns policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes, head of customer operations, answer 2.1: “At least 70% of routine tickets closed without a person, and zero policy breaches.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Unused item in original condition returned within 30 days of delivery (day 0 to day 30, where delivery day is day 0 and day 30 is inside; not final-sale, not gift, not our error, no R11 triggers).** First: Issue a full refund to the original payment method (capped at amount paid minus any prior refunds), deduct the $8 return label fee once per return, do not refund the original shipping fee, and create a charged return shipping label. If the single refund exceeds $250, request approval in #refund-approvals before issuing it. It ends: solved (or open, waiting for approval.decided if over $250).
- **Unused item in original condition returned on day 31 to day 60 after delivery (not final-sale, not our error, no R11 triggers).** First: Offer the customer their choice of store credit (capped at amount paid minus prior refunds, less the $8 label fee once per return, original shipping not refunded) or an exchange, with the amounts, and wait if they have not chosen. Once chosen, issue the store credit or exchange and create a charged return shipping label. If store credit exceeds $250, request approval in #refund-approvals first. It ends: waiting_on_customer until the customer chooses; solved once processed (or open, waiting for approval.decided if credit is over $250).
- **Non-defective item returned after day 60 from delivery.** First: Refuse the return; issue no refund, store credit, exchange, or return label. It ends: solved.
- **Item defective in normal use (worn or not) within 1 year of delivery.** First: Send a replacement of the same item at once (unless the customer has already declined a replacement), issue a free return shipping label, refund the original shipping fee, and tell the customer how to decline the replacement. If that is not possible: If the replacement is out of stock or declined by the customer, refund the item in full (capped at amount paid minus prior refunds) plus the original shipping fee, with a free return shipping label. If the refund exceeds $250, request approval in #refund-approvals first. It ends: solved (or open, waiting for approval.decided if refund is over $250).
- **Defective item reported after 1 year from delivery.** First: Refuse the return as outside the 1-year defective coverage window. It ends: solved.
- **Wrong item received (our error).** First: Hand the ticket over to a person without moving money or issuing a replacement, because no rule specifies whether to replace or refund first (under R5 the return label is free and original shipping is refunded). It ends: with_person (waits for support team). **Our default: nobody said what happens first.**
- **Item damaged on arrival (our error).** First: Send a replacement of the same item at once (unless the customer has already declined a replacement), issue a free return shipping label, refund the original shipping fee, and tell the customer how to decline the replacement. If that is not possible: If the replacement is out of stock or declined by the customer, refund the item in full (capped at amount paid minus prior refunds) plus the original shipping fee, with a free return shipping label. If the refund exceeds $250, request approval in #refund-approvals first. It ends: solved (or open, waiting for approval.decided if refund is over $250).
- **Final-sale item that is not defective.** First: Refuse the return; issue no refund, store credit, exchange, or return label. It ends: solved.
- **Final-sale item that is defective in normal use within 1 year of delivery.** First: Send a replacement of the same item at once (unless already declined), issue a free return label, refund original shipping, and tell the customer how to decline. If that is not possible: If out of stock or declined, refund the item in full plus original shipping with a free return label (requesting approval in #refund-approvals first if over $250). It ends: solved (or open, waiting for approval.decided if refund is over $250).
- **Used or worn item that is not defective.** First: Refuse the return, because non-defective returns require the item to be unused in original condition. It ends: solved.
- **Item returned without parts it was sold with.** First: Apply a 15% deduction on that item before computing the refund or store credit, subject to the R6 cap and R5 label fee. It ends: solved (or waiting_on_customer / open for approval depending on window and amount).
- **Returned kit part.** First: Compute the refund or store credit for the returned kit part as kit price × part list price ÷ sum of the kit's list prices, subject to the R6 cap and R5 label fee. It ends: solved (or waiting_on_customer / open for approval depending on window and amount).
- **Gift recipient requesting a return.** First: Issue store credit only (never a cash refund to the original payment method), following the applicable return window and deductions. If the store credit exceeds $250, request approval in #refund-approvals first. It ends: solved (or open, waiting for approval.decided if over $250).
- **Request missing both an order number and an email matching the order.** First: Ask the customer for an order number or an email address that matches the order, and take no other action. It ends: waiting_on_customer (waits for customer).
- **Single refund or store credit above $250 ($250 exactly does not require approval).** First: Request approval in #refund-approvals and do not issue the refund or store credit until approved. If that is not possible: If approval is declined, do not issue the refund or store credit; hand the ticket over to a person. It ends: open (waits for approval.decided event).
- **Ticket mentions an injury or safety incident.** First: Hand the ticket over to a person without taking any money or fulfillment actions. It ends: with_person (waits for support team).
- **Ticket contains a legal threat.** First: Hand the ticket over to a person without taking any money or fulfillment actions. It ends: with_person (waits for support team).
- **Order has an open payment dispute.** First: Hand the ticket over to a person without taking any money or fulfillment actions. It ends: with_person (waits for support team).
- **Customer has more than 3 returns in the last 90 days.** First: Hand the ticket over to a person without taking any money or fulfillment actions. It ends: with_person (waits for support team).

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
