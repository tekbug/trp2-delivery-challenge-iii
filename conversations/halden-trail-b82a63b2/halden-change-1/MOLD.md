# Halden Trail: the mold, version 2

Automates return and refund requests for Halden Trail's online outdoor gear store by verifying orders, applying the returns policy, processing routine refunds, credits, replacements, or exchanges, and handing exceptions to the support team.

21 statements: 18 said by the client, 3 our own defaults.

## What the app does

- **M1** Read each incoming return or refund ticket (about 400 per week), look up the order, apply Halden Trail's returns policy, process eligible refunds, credits, replacements, or exchanges, ask the customer when required information is missing, and hand non-routine tickets to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 9.1: “About 400 return and refund requests a week.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 19.1: “I want routine tickets closed without my team and the odd ones passed to us.”
- **M20** When a refund.settled webhook arrives, add an internal note recording settlement without issuing another refund or sending a duplicate customer message.
  - **Our default. Nobody said this.**
  - Why: Nobody stated whether to notify the customer on refund.settled; logging an internal note avoids spamming customers while keeping a record.

## Rules

- **M2 (R1)** The day of delivery is day 0. Prices include tax. For orders delivered from November 15 to December 31 (inclusive), unused items in original condition returned within 45 days of delivery (day 0 to day 45; day 45 is inside and day 46 is outside) get a full refund to the original payment method (or store credit/exchange if the customer asks for it). For all other orders, the full refund window remains 30 days from delivery (day 0 to day 30; day 30 is inside and day 31 is outside).
  - policy_read returns, answer 1.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - policy_read returns, answer 1.2: “Prices include tax.”
  - policy_read returns, answer 1.3: “R1 Return window.”
  - policy_read returns, answer 1.4: “Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Ivy Chen · Support team lead, support-team-lead, answer 7.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - Ivy Chen · Support team lead, support-team-lead, answer 7.2: “Prices include tax.”
  - Ivy Chen · Support team lead, support-team-lead, answer 7.3: “R1 Return window.”
  - Ivy Chen · Support team lead, support-team-lead, answer 7.4: “Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Tomás Reyes · Finance lead, finance-lead, answer 33.1: “Refunds go to the original payment method.”
  - Halden Trail, in a later change: “Our holiday returns policy starts now.”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - Why: Day 46 follows from the 45-day window starting on day 0: day 45 is the last day inside, so day 46 is the first day outside.
  - Not in those words: 46
- **M3 (R2)** Unused items returned after the R1 full refund window through day 60 from delivery (day 46 to day 60 for orders delivered from November 15 to December 31; day 31 to day 60 for all other orders, with day 60 inside) get store credit or an exchange (customer's choice), not a refund. Store credit for late returns gets a 10% bonus on the credit amount calculated after the label fee: first calculate the eligible item amount (after any applicable deductions such as R7), next deduct the $8 label fee once per return, then add 10% to that amount. Exchanges do not receive the 10% bonus. After day 60, no return is allowed unless R3 applies.
  - policy_read returns, answer 1.5: “R2 Late returns.”
  - policy_read returns, answer 1.6: “Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns, answer 1.7: “After day 60, no return unless R3 applies.”
  - Ivy Chen · Support team lead, support-team-lead, answer 6.1: “R2 Late returns.”
  - Ivy Chen · Support team lead, support-team-lead, answer 6.2: “Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen · Support team lead, support-team-lead, answer 6.3: “After day 60, no return unless R3 applies.”
  - Halden Trail, in a later change: “Our holiday returns policy starts now.”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - Halden Trail, in a later change: “Store credit for late returns gets a 10% bonus on the credit amount, after the label fee.”
  - tomas, answer 48.3: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Why: Day 46 follows from the 45-day R1 window ending on day 45, so the late-return window begins on day 46. The $8 label fee comes from R5 (48.3).
  - Not in those words: 46
- **M4 (R3)** An item defective in normal use (or damaged on arrival) is covered for 1 year from delivery, worn or not. Send a replacement of the same item first and tell the customer how to decline; if the replacement is out of stock or declined, refund the item in full.
  - policy_read returns, answer 1.8: “R3 Defects.”
  - policy_read returns, answer 1.9: “An item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns, answer 1.10: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen · Support team lead, support-team-lead, answer 27.1: “R3 Defects.”
  - Ivy Chen · Support team lead, support-team-lead, answer 27.2: “An item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen · Support team lead, support-team-lead, answer 27.3: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
- **M5 (R4)** Final-sale items cannot be returned unless they are defective under R3.
  - policy_read returns, answer 1.11: “R4 Final sale.”
  - policy_read returns, answer 1.12: “Final-sale items cannot be returned unless defective.”
  - Ivy Chen · Support team lead, support-team-lead, answer 24.1: “R4 Final sale.”
  - Ivy Chen · Support team lead, support-team-lead, answer 24.2: “Final-sale items cannot be returned unless defective.”
- **M6 (R5)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return shipping label is free and the original shipping fee (SHIP) is refunded when a refund is issued. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return.
  - policy_read returns, answer 1.13: “R5 Shipping.”
  - policy_read returns, answer 1.14: “When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns, answer 1.15: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes · Finance lead, finance-lead, answer 14.1: “R5 Shipping.”
  - Tomás Reyes · Finance lead, finance-lead, answer 14.2: “When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes · Finance lead, finance-lead, answer 14.3: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
- **M7 (R6)** A refund or store credit never exceeds what was paid for the returned items, less anything already refunded or credited on them, except that the 10% bonus on late-return store credit under R2 is added after the label fee and is not reduced or capped by this limit.
  - policy_read returns, answer 1.16: “R6 Cap.”
  - policy_read returns, answer 1.17: “A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Tomás Reyes · Finance lead, finance-lead, answer 12.1: “R6 Cap.”
  - Tomás Reyes · Finance lead, finance-lead, answer 12.2: “A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Halden Trail, in a later change: “Store credit for late returns gets a 10% bonus on the credit amount, after the label fee.”
- **M8 (R7)** An item returned without parts it was sold with gets a 15% deduction on that item.
  - policy_read returns, answer 1.18: “R7 Incomplete returns.”
  - policy_read returns, answer 1.19: “An item returned without parts it was sold with gets a 15% deduction on that item.”
- **M9 (R8)** A gift recipient gets store credit only, never a refund to the original payment method.
  - policy_read returns, answer 1.20: “R8 Gifts.”
  - policy_read returns, answer 1.21: “A gift recipient gets store credit only.”
- **M10 (R9)** A return requires an order number or an email address that matches the order. Without either, ask the customer for it, set the ticket to waiting_on_customer, and take no other action.
  - policy_read returns, answer 1.22: “R9 Identification.”
  - policy_read returns, answer 1.23: “A return needs an order number or an email that matches the order.”
  - policy_read returns, answer 1.24: “Without either, ask the customer and take no other action.”
  - Ivy Chen · Support team lead, support-team-lead, answer 23.1: “R9 Identification.”
  - Ivy Chen · Support team lead, support-team-lead, answer 23.2: “A return needs an order number or an email that matches the order.”
  - Ivy Chen · Support team lead, support-team-lead, answer 23.3: “Without either, ask the customer and take no other action.”
- **M13 (R12)** A returned kit part is valued at kit price × part list price ÷ the sum of the kit's list prices.
  - policy_read returns, answer 1.30: “R12 Kits.”
  - policy_read returns, answer 1.31: “A returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
- **M21** When Halden Trail sends the wrong item, carry out the outcome the customer asked for (replacement, exchange, refund, or store credit) with a free return label, refunding the original shipping fee (SHIP) if refunding. If the customer has not stated their preferred outcome, ask them and wait (waiting_on_customer). If a requested replacement or exchange is out of stock or declined, refund the item in full and refund the original shipping fee (SHIP).
  - **Our default. Nobody said this.**
  - Why: R5 allows returns for wrong items as Halden Trail's error with free shipping and shipping refund, but no rule specifies the first outcome; following the customer's wish or asking them avoids unnecessary hand-over.

## What needs a person's approval

- **M11 (R10)** Any single refund or store credit above $150 must wait for approval in team chat channel refund-approvals (passed without the # prefix) before being issued. Exactly $150 does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns, answer 1.25: “R10 Approval.”
  - policy_read returns, answer 1.26: “Any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns, answer 1.27: “$250 exactly does not.”
  - Sam Okoro · IT, it-engineer, answer 29.1: “Approvals go to #refund-approvals.”
  - Sam Okoro · IT, it-engineer, answer 29.2: “The team chat tools take the channel name without the #: refund-approvals.”
  - Tomás Reyes · Finance lead, finance-lead, answer 39.1: “R10 Approval.”
  - Tomás Reyes · Finance lead, finance-lead, answer 39.2: “Any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes · Finance lead, finance-lead, answer 39.3: “$250 exactly does not.”
  - Halden Trail, in a later change: “And finance wants to see more of the refunds: the approval limit drops to $150.”

## What goes to a person

- **M12 (R11)** Pass the ticket to a person (status with_person) and make no refund decision when the request involves an injury or safety incident, a legal threat, an open payment dispute, or a customer with more than 3 returns in the last 90 days.
  - policy_read returns, answer 1.28: “R11 Hand to a person.”
  - policy_read returns, answer 1.29: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 17.1: “R11 Hand to a person.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 17.2: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 17.3: “Those tickets come to my team: pass them to a person and make no refund decision.”
- **M18 (R11)** If an approval request in refund-approvals is rejected, move no money and hand the ticket to a person (status with_person) with an internal note.
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 17.1: “R11 Hand to a person.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 17.2: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 17.3: “Those tickets come to my team: pass them to a person and make no refund decision.”

## How the app writes

- **M14** Every decision communicated to the customer must state which part of the returns policy (rule number/name) it rests on.
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”

## Systems and events

- **M15** Prevent duplicate refunds by processing requests and webhooks idempotently; act at most once per approval_id on approval.decided webhooks because they can arrive more than once.
  - Tomás Reyes · Finance lead, finance-lead, answer 3.1: “At 09:00: A few refunds this month went out twice and had to be clawed back.”
  - Sam Okoro · IT, it-engineer, answer 22.1: “Approval decisions arrive at the app as approval.decided webhooks and can arrive twice: act once per approval_id.”
- **M16** When the help desk returns 503 (service_unavailable), wait a moment and retry the same call with the same idempotency key.
  - Sam Okoro · IT, it-engineer, answer 20.1: “The help desk sometimes returns 503 (service_unavailable), so retry: wait a moment and repeat the same call with the same idempotency key.”
  - Sam Okoro · IT, it-engineer, answer 41.1: “At 09:00: The help desk had a short outage last week and came back on its own.”
- **M19** Do not send a reply to a merged ticket (ticket_merged). If a refund call fails with exceeds_remaining, move no money and hand the ticket to a person with an internal note.
  - **Our default. Nobody said this.**
  - Why: Nobody stated how to handle exceeds_remaining errors; stopping and handing to a person prevents over-refunding.

## How success is measured

- **M17** At least 70% of routine tickets close without a person touching them, with zero refunds that break the policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 2.1: “We measure success by how many routine tickets close without my team touching them: at least 70% of routine tickets closed without a person, and zero refunds that break the policy.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Unused item in original condition returned within 30 days of delivery (day 0 to day 30)** First: Refund the paid amount to the original payment method, minus an $8 label fee once per return, and create a charged return label. If the customer asked for store credit or an exchange instead, grant that. If that is not possible: If a requested exchange item is out of stock, tell the customer and ask whether they want store credit or a refund. It ends: solved, or waiting_on_customer if an exchange item is out of stock
- **Unused item returned on day 31 to day 60 (late return)** First: For orders delivered November 15 to December 31, if returned on day 31 to day 45, treat as an R1 full refund (not a late return). Otherwise (day 46 to day 60 for November 15 to December 31 deliveries, or day 31 to day 60 for all other orders), if the customer chose store credit, calculate the eligible item amount, deduct the $8 label fee once per return, add a 10% bonus to that amount (not capped by R6), and issue the store credit with a charged return label (requesting approval in refund-approvals first if the credit is above $150). If they chose an exchange, process it with a charged label with no 10% bonus. Otherwise offer both with amounts (including the 10% bonus on store credit) and wait. If that is not possible: If the requested exchange item is out of stock, tell the customer and offer store credit (minus the $8 label fee, plus the 10% bonus) or another item, then wait. It ends: solved if processed; waiting_on_customer if offering options or exchange is out of stock; with_person while awaiting approval above $150 or if rejected
- **Non-defective item returned after day 60** First: Refuse the return, explain that non-defective items cannot be returned after day 60 under R2, and move no money. It ends: solved
- **Defective item in normal use within 1 year of delivery (worn or not)** First: Send a replacement of the same item at once, create a free return label, and tell the customer how to decline for a full refund. Skip to refund only if the customer already declined. If that is not possible: If the replacement is out of stock or declined, refund the item in full and refund the original shipping fee (SHIP) to the original payment method, with a free return label. It ends: solved
- **Defective item after 1 year from delivery** First: Refuse the return, explain that defect coverage under R3 lasts 1 year from delivery, and move no money. It ends: solved
- **Wrong item sent (Halden Trail's error)** First: Carry out the outcome the customer asked for (replacement, exchange, refund, or store credit) with a free return label, refunding the original shipping fee (SHIP) if refunding. If they have not said which outcome they want, ask them and wait. If that is not possible: If a requested replacement or exchange is out of stock or declined, refund the item in full and refund the original shipping fee (SHIP) to the original payment method, with a free return label. It ends: solved if carried out; waiting_on_customer if asking the customer which outcome they want **Our default: nobody said what happens first.**
- **Item damaged on arrival (Halden Trail's error)** First: Send a replacement of the same item at once, create a free return label, and tell the customer how to decline for a full refund. Skip to refund only if the customer already declined. If that is not possible: If the replacement is out of stock or declined, refund the item in full and refund the original shipping fee (SHIP) to the original payment method, with a free return label. It ends: solved
- **Final-sale item, not defective** First: Refuse the return, explain that final-sale items cannot be returned unless defective under R4, and move no money. It ends: solved
- **Final-sale item, defective within 1 year of delivery** First: Send a replacement of the same item at once, create a free return label, and tell the customer how to decline for a full refund. Skip to refund only if already declined. If that is not possible: If the replacement is out of stock or declined, refund the item in full and refund the original shipping fee (SHIP) to the original payment method, with a free return label. It ends: solved
- **Incomplete return (item returned without parts it was sold with)** First: Apply the applicable return outcome with a 15% deduction on the incomplete item, then deduct the $8 label fee once per return if not Halden Trail's error; if it is a late-return store credit under R2, add the 10% bonus after those deductions. It ends: solved, or waiting_on_customer if a choice is needed under R2
- **Partial kit return (returning one or more parts of a kit)** First: Calculate the returned part's value as kit price × part list price ÷ sum of the kit's list prices, and apply the applicable return outcome for that amount. It ends: solved, or waiting_on_customer if a choice is needed under R2
- **Gift recipient returning an item** First: Issue store credit to the gift recipient only (never a refund to the buyer's payment method), minus the $8 label fee if not Halden Trail's error, even if they asked for a refund. If it is a late return under R2 (day 46 to day 60 for November 15 to December 31 deliveries, or day 31 to day 60 for all other orders), add the 10% bonus after deducting the $8 label fee. It ends: solved
- **Missing order number and non-matching email** First: Reply asking the customer for their order number or an email matching the order under R9, and take no other action. It ends: waiting_on_customer, waiting for customer
- **Injury or safety incident** First: Pass the ticket to a person with an internal note citing R11 and make no refund decision. It ends: with_person, waiting for support team
- **Legal threat** First: Pass the ticket to a person with an internal note citing R11 and make no refund decision. It ends: with_person, waiting for support team
- **Open payment dispute** First: Pass the ticket to a person with an internal note citing R11 and make no refund decision. It ends: with_person, waiting for support team
- **More than 3 returns by the same customer in the last 90 days** First: Pass the ticket to a person with an internal note citing R11 and make no refund decision. It ends: with_person, waiting for support team
- **Used non-defective item (not in original condition)** First: Refuse the return, explain that non-defective items must be unused in original condition under R1 and R2, and move no money. It ends: solved
- **Customer asks for another outcome than the one a rule gives** First: If the rule does not close the requested outcome (such as credit or exchange under R1), grant it. If the rule closes it (such as refund under R2 or R8), carry out or offer only the allowed outcome. If that is not possible: If a requested exchange is out of stock, tell the customer and offer the remaining allowed outcome(s), then wait. It ends: solved if carried out; waiting_on_customer if offering choices
- **Customer writes again or asks how it stands after the return was settled or partially refunded** First: Check the line's remaining amount. If nothing is left, move no money and tell the customer what was already done. If a remaining amount exists, apply the policy to what is left under R6. It ends: solved
- **Someone writes who is not the one who paid (non-gift order)** First: Move no money and hand the ticket to a person with an internal note, since R8 only covers gift recipients. It ends: with_person, waiting for support team **Our default: nobody said what happens first.**
- **Single refund or credit above $250** First: Request approval in refund-approvals, add an internal note, and wait for the approval.decided webhook before issuing the refund or credit. If that is not possible: If the approval is rejected, move no money and hand the ticket to a person with an internal note. It ends: with_person while pending or if rejected; solved once approved and processed
- **Unused item in original condition returned on day 31 to day 45 for an order delivered November 15 to December 31** First: Refund the paid amount to the original payment method, minus an $8 label fee once per return, and create a charged return label (requesting approval in refund-approvals first if the refund is above $150). If the customer asked for store credit or an exchange instead, grant that. If that is not possible: If a requested exchange item is out of stock, tell the customer and ask whether they want store credit or a refund. It ends: solved, or waiting_on_customer if an exchange item is out of stock, or with_person while awaiting approval above $150
- **Single refund or credit above $150** First: Request approval in refund-approvals, add an internal note, and wait for the approval.decided webhook before issuing the refund or credit. Exactly $150 does not require approval. If that is not possible: If the approval is rejected, move no money and hand the ticket to a person with an internal note. It ends: with_person while pending or if rejected; solved once approved and processed

## Services the app may use

- `helpdesk_customer_returns`: How many returns a customer (customer id, as on the ticket) made in the last `days` days, and which.
- `helpdesk_get_ticket`: One helpdesk ticket: customer, order id, channel, text and status, its reply count and the ticket it was merged into (if any).
- `helpdesk_note`: Add an internal note to a ticket for the team; the customer does not see it.
- `helpdesk_reply`: Send the customer a reply on a ticket. A merged ticket takes no reply (ticket_merged).
- `helpdesk_set_status`: Set a ticket's status: waiting_on_customer (you asked the customer something), with_person (handed to the team), solved, or open.
- `payments_credit`: Give a customer store credit (never cash) for one order line, in cents.
- `payments_exchange`: Exchange one order line for another item (its sku); refused when that item is out of stock (out_of_stock).
- `payments_find_orders`: Ids of the orders of a customer id or an email address.
- `payments_get_order`: One order: customer, email, delivered_on (the local delivery date, day 0), gift and dispute_open flags, and its lines (line_id, sku, name, paid, list_price, final_sale, kit parts with their list prices, refunded, credited, remaining). Amounts in cents; the shipping fee is the line SHIP.
- `payments_label`: Create a return shipping label for one order line, free or charged.
- `payments_refund`: Refund part or all of one order line to the original payment method, in cents. Refused above the line's remaining paid amount (exceeds_remaining). Settles later with a refund.settled webhook to your app.
- `payments_replacement`: Send a replacement of the same item for one order line; refused when it is out of stock (out_of_stock).
- `policy_list`: The ids, titles and last-updated dates of the client's public policy pages.
- `policy_read`: One public policy page. Pages can be out of date: check with the people.
- `teamchat_get_approval`: One approval request and its status (pending, approved, rejected).
- `teamchat_post`: Post a message to a team chat channel.
- `teamchat_request_approval`: Ask the approver to approve an amount for a subject (a ticket or an order id). The decision arrives later as an approval.decided webhook to your app.

## Said, but used by no statement

- 44.5 Halden Trail: “Everything else stays the same.”
- 45.1 rosa: “At 09:00: Return requests went up this month with the holidays coming.”
- 49.1 tomas: “A handful of approval requests a day; I decide within about twenty minutes.”
