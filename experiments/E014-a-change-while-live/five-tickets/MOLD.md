# Halden Trail: the mold, version 1

Automate routine return, refund, store credit, exchange, and replacement requests for Halden Trail's online outdoor gear customers while routing exceptions and high-value approvals to the support and finance teams.

24 statements: 19 said by the client, 5 our own defaults.

## What the app does

- **M1** Read each incoming return or refund ticket, look up the order, apply Halden Trail's returns policy, process eligible refunds, store credits, exchanges, or replacements, ask the customer when required details are missing, and hand exceptions to support staff.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”

## Rules

- **M2 (R1)** Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. Delivery day is day 0, so day 30 is inside the window and day 31 is outside. If the customer asks for store credit or an exchange instead, honor their requested outcome.
  - policy_read returns-policy, answer 1.1: “R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - policy_read returns-policy, answer 1.2: “The day of delivery is day 0, so day 30 is inside and day 31 is outside.”
- **M3 (R2)** Unused items returned on day 31 to day 60 from delivery get store credit or an exchange, not a refund. If the customer has not chosen between credit and exchange (or asked for a refund), offer both with amounts and wait. After day 60, no return is allowed unless the item is defective.
  - policy_read returns-policy, answer 1.3: “R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns-policy, answer 1.4: “After day 60, no return unless it is defective.”
- **M4 (R3)** An item defective in normal use or damaged on arrival is covered for 1 year from delivery, worn or not. Send a replacement of the same item first and tell the customer how to decline it; if the replacement is out of stock or declined, refund the item in full.
  - policy_read returns-policy, answer 1.5: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns-policy, answer 1.6: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen, support team lead, answer 14.1: “R3: an item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen, support team lead, answer 14.2: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Why: Ivy answered the question about items damaged on arrival by citing R3 (14.1, 14.2), so R3 applies to both defective items and items damaged on arrival.
- **M5 (R4)** Final-sale items cannot be returned unless defective.
  - policy_read returns-policy, answer 1.7: “R4: final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded when a refund is issued. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return.
  - policy_read returns-policy, answer 1.8: “R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns-policy, answer 1.9: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit never exceeds what was paid for the returned items, less anything already refunded or credited on them. When nothing remains to be refunded or credited, move no money and tell the customer what was already done.
  - policy_read returns-policy, answer 1.10: “R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
- **M8 (R7)** An item returned without parts it was sold with gets a 15% deduction on that item.
  - policy_read returns-policy, answer 1.11: “R7: an item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient gets store credit only, issued to the gift recipient, even if they ask for a refund.
  - policy_read returns-policy, answer 1.12: “R8: a gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. Without either, ask the customer for them, set the ticket to waiting_on_customer, and take no other action.
  - policy_read returns-policy, answer 1.13: “R9: a return needs an order number or an email that matches the order.”
  - policy_read returns-policy, answer 1.14: “Without either, ask the customer and take no other action.”
- **M13 (R12)** A returned kit part is valued at kit price times part list price divided by the sum of the kit's list prices.
  - policy_read returns-policy, answer 1.18: “R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
- **M20** When a customer reports receiving the wrong item (Halden Trail's error), provide a free return label and carry out the outcome the customer asked for (replacement, exchange, store credit, or a full refund including the original shipping fee). If the customer has not stated which outcome they want, ask them and set the ticket to waiting_on_customer. If a requested replacement or exchange is out of stock or declined, refund the item and the original shipping fee in full.
  - **Our default. Nobody said this.**
  - Why: R5 allows wrong-item returns with a free label and refunded original shipping, leaving only the outcome open, so the customer's wish settles it and the app asks if they have not said.
- **M24** Deduct the $8 label fee once per return ticket from the refund or store credit amount when the return is not Halden Trail's error.
  - **Our default. Nobody said this.**
  - Why: Deducting once per ticket from the payout matches the wording of R5 ('deducted once per return') without charging a customer's card separately.

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit above $250 must wait for approval in #refund-approvals before moving money. $250 exactly does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns-policy, answer 1.15: “R10: any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns-policy, answer 1.16: “$250 exactly does not.”
  - Sam Okoro, IT, answer 20.4: “Approvals go to #refund-approvals.”

## What goes to a person

- **M12 (R11)** Hand the ticket to a person (status with_person) without moving money or creating labels when there is an injury or safety incident, a legal threat, an open payment dispute on the order, or more than 3 returns by the same customer in the last 90 days.
  - policy_read returns-policy, answer 1.17: “R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.”
- **M21** When an approval request over $250 in #refund-approvals is declined, move no money and hand the ticket to a person.
  - **Our default. Nobody said this.**
  - Why: No client statement specifies whether a declined approval should be refused outright or offered an alternative; handing to a person avoids promising or refusing the wrong thing.
- **M22** When someone who is not the buyer writes about a non-gift order, hand the ticket to a person without moving money.
  - **Our default. Nobody said this.**
  - Why: No client statement covers third-party requests on non-gift orders; handing to a person prevents unauthorized refunds or disclosures.
- **M23** When a customer returns a whole kit missing one part, hand the ticket to a person without moving money.
  - **Our default. Nobody said this.**
  - Why: It is unspecified whether R7 (15% deduction) or R12 (kit-part formula) governs a whole kit returned missing a part; handing to a person avoids an incorrect deduction.

## How the app writes

- **M14** Customer replies must be plain and short, state which policy clause the decision rests on, and sign "Halden Trail Support".
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”
  - Ivy Chen, support team lead, answer 14.3: “Replies are plain and short, name the clause, and sign "Halden Trail Support".”

## Systems and events

- **M15** Retry helpdesk calls when the help desk returns HTTP 503.
  - Sam Okoro, IT, answer 5.1: “The help desk sometimes returns 503, so retry.”
- **M16** Include an idempotency key on every money call so retries or duplicate events never issue duplicate refunds, credits, exchanges, replacements, or labels.
  - Sam Okoro, IT, answer 18.1: “Put an idempotency key on every money call.”
- **M17** Approval decisions arrive as approval.decided events and can arrive more than once; handle duplicate deliveries idempotently without repeating actions.
  - Sam Okoro, IT, answer 18.2: “Approval decisions can arrive twice.”
  - Sam Okoro, IT, answer 20.5: “Decisions arrive as approval.decided deliveries, and they can arrive twice.”
- **M18** Run in test mode against the practice copy of the services (which contains sample tickets and orders such as T-E1, HT-101, and kit order HT-109).
  - Sam Okoro, IT, answer 20.1: “The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101.”
  - Sam Okoro, IT, answer 20.2: “Order HT-109 is a kit.”
  - Sam Okoro, IT, answer 20.3: “Test mode only.”

## How success is measured

- **M19** Success is closing at least 70% of routine tickets without a person touching them and having zero refunds or actions that break the policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes, head of customer operations, answer 2.1: “At least 70% of routine tickets closed without a person, and zero policy breaches.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Unused item in original condition returned on day 0 to day 30 from delivery, customer asks for a refund or does not specify** First: Create a charged ($8) return label and refund the item price paid minus $8 to the original payment method (original shipping is not refunded). It ends: solved
- **Unused item in original condition returned on day 0 to day 30 from delivery, customer asks for store credit or an exchange** First: Create a charged ($8) return label and issue store credit (item price paid minus $8) or process the requested exchange, as the customer asked. If that is not possible: If the requested exchange item is out of stock, offer store credit (with the amount) or a refund to the original payment method and wait for the customer's reply. It ends: solved (or waiting_on_customer if the exchange item is out of stock)
- **Unused item returned on day 31 to day 60 from delivery, customer asks for a refund or has not chosen between credit and exchange** First: Refuse a refund if asked, offer the customer a choice between store credit (stating the amount after the $8 label fee) or an exchange, and wait. It ends: waiting_on_customer, waiting for the customer to choose store credit or an exchange
- **Unused item returned on day 31 to day 60 from delivery, customer asks for store credit or an exchange** First: Create a charged ($8) return label and issue store credit (item price paid minus $8) or process the requested exchange, as the customer chose. If that is not possible: If the requested exchange item is out of stock, offer store credit (with the amount) or another exchange item and wait for the customer's reply. It ends: solved (or waiting_on_customer if the exchange item is out of stock)
- **Non-defective item returned after day 60 from delivery** First: Refuse the return under R2 and take no money or label action. It ends: solved
- **Item defective in normal use within 1 year of delivery (worn or not, including final-sale)** First: Create a free return label and send a replacement of the same item at once, telling the customer how to decline it. If that is not possible: If the replacement is out of stock or the customer declines it, refund the item in full and refund the original shipping fee to the original payment method. It ends: solved
- **Defective item reported after 1 year from delivery** First: Refuse the return as outside the 1-year defect window under R3 and take no money or label action. It ends: solved
- **Item damaged on arrival (our error)** First: Create a free return label and send a replacement of the same item at once, telling the customer how to decline it. If that is not possible: If the replacement is out of stock or the customer declines it, refund the item in full and refund the original shipping fee to the original payment method. It ends: solved
- **Wrong item received (our error)** First: Create a free return label and carry out the outcome the customer asked for (replacement, exchange, store credit, or full refund with original shipping refunded). If they have not said which outcome they want, ask them and wait. If that is not possible: If a requested replacement or exchange is out of stock or declined, refund the item in full and refund the original shipping fee to the original payment method. It ends: solved (or waiting_on_customer if asking which outcome they want) **Our default: nobody said what happens first.**
- **Final-sale item that is not defective** First: Refuse the return under R4 and take no money or label action. It ends: solved
- **Item returned without parts it was sold with** First: Apply the applicable return rule (R1 or R2) with a 15% deduction on that item's price paid. It ends: solved (or waiting_on_customer if choosing between credit and exchange under R2)
- **Returned kit part** First: Apply the applicable return rule using the kit part's prorated value: kit price times part list price divided by the sum of the kit's list prices. It ends: solved (or waiting_on_customer if choosing between credit and exchange under R2)
- **Gift recipient returns an eligible item (including when asking for a cash refund)** First: Create the return label and issue store credit only to the gift recipient (the person who asked) for the eligible amount, even if they asked for a refund. It ends: solved
- **Missing order number and no matching email address** First: Ask the customer for their order number or the email address matching the order under R9 and take no other action. It ends: waiting_on_customer, waiting for the customer's reply
- **Injury or safety incident mentioned** First: Hand the ticket to a person immediately without moving money or creating labels, and add an internal note citing R11. It ends: with_person, waiting for support staff
- **Legal threat mentioned** First: Hand the ticket to a person immediately without moving money or creating labels, and add an internal note citing R11. It ends: with_person, waiting for support staff
- **Order has an open payment dispute** First: Hand the ticket to a person immediately without moving money or creating labels, and add an internal note citing R11. It ends: with_person, waiting for support staff
- **Customer has more than 3 returns in the last 90 days** First: Hand the ticket to a person immediately without moving money or creating labels, and add an internal note citing R11. It ends: with_person, waiting for support staff
- **Item was already partially refunded or credited and customer writes again about the same item** First: Calculate any eligible refund or credit against the remaining unrefunded amount under R6; if nothing remains, move no money and tell the customer what was already done. It ends: solved
- **Customer writes again or asks how a request stands after it was already settled** First: Move no money and create no new label or replacement; reply to the customer explaining what was already done and citing the policy clause used. It ends: solved
- **Someone who is not the buyer writes about a non-gift order** First: Hand the ticket to a person without moving money or creating labels, and add an internal note about the requester mismatch. It ends: with_person, waiting for support staff **Our default: nobody said what happens first.**
- **Single refund or store credit above $250** First: Request approval in #refund-approvals for the amount in cents, move no money yet, and tell the customer the request is under review. If that is not possible: If approval is declined, move no money and hand the ticket to a person. It ends: open while waiting for approval.decided, then solved if approved or with_person if declined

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
