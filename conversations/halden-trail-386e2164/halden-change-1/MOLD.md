# Halden Trail: the mold, version 2

An automated returns and refunds app for Halden Trail's customer operations team that reads incoming helpdesk return requests, checks order and policy rules, processes routine refunds, store credits, exchanges, and replacements, asks customers for missing information, requests team chat approval over $250, and hands complex cases to a person.

23 statements: 22 said by the client, 1 our own defaults.

## What the app does

- **M1** The app reads each incoming return or refund request (handling roughly 400 requests a week, with seasonal increases and high volume of gift and late-return requests), looks up the order, applies Halden Trail's returns policy, issues refunds, store credits, exchanges, or replacements, asks the customer when information is missing, and hands non-routine tickets to the support team.
  - Halden Trail, in the request: “We sell outdoor gear online and get about 400 return and refund requests a week.”
  - Halden Trail, in the request: “We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team.”
  - rosa, answer 14.1: “About 400 return and refund requests a week.”
  - rosa, answer 15.1: “At 09:00: Return requests went up this month with the holidays coming.”
  - ivy, answer 40.1: “At 09:00: Customers ask about gifts and late returns most at this time of year.”

## Rules

- **M2** Return windows are counted from the local delivery date as day 0, so day 30 is inside a 30-day window and day 31 is outside, and day 45 is inside a 45-day window and day 46 is outside. All item prices include tax.
  - policy_read returns, answer 1.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - policy_read returns, answer 1.2: “Prices include tax.”
  - Ivy Chen · Support team lead, support-team-lead, answer 6.1: “{"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - Ivy Chen · Support team lead, support-team-lead, answer 6.2: “Prices include tax.”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - ivy, answer 45.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - ivy, answer 45.2: “Prices include tax.”
  - Why: Day 46 follows from counting delivery as day 0 (45.1) for a 45-day window (44.2): day 45 is the last day inside the window, so day 46 is the first day outside it.
  - Not in those words: 46
- **M3 (R1 Return window)** Unused items in original condition returned within the full-refund window receive a full refund to the original payment method: orders delivered from November 15 to December 31 (inclusive) get 45 days (day 0 through day 45, counted from the local delivery date as day 0), and all other orders keep 30 days (day 0 through day 30). If the customer asks for store credit or an exchange instead within their full-refund window, the app grants that requested outcome without the late-return bonus.
  - policy_read returns, answer 1.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - policy_read returns, answer 1.3: “R1 Return window.”
  - policy_read returns, answer 1.4: “Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - ivy, answer 6.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - ivy, answer 6.3: “R1 Return window.”
  - ivy, answer 6.4: “Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.”
  - Halden Trail, in a later change: “Our holiday returns policy starts now.”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - Halden Trail, in a later change: “Everything else stays the same.”
- **M4 (R2 Late returns)** For orders delivered from November 15 to December 31 (inclusive), the late-return window is day 46 through day 60 (counted from delivery as day 0); for all other orders, the late-return window is day 31 through day 60. Unused items returned in the late-return window receive store credit or an exchange, not a refund. Store credit for late returns gets a 10% bonus calculated after deducting the label fee: start from the item's paid amount (or kit-part value under R12, less any 15% R7 incomplete-return deduction), deduct the $8 label fee once per return, and then add 10% to the resulting credit amount. If the customer has not chosen between credit and exchange, the app offers both with amounts (including the 10% bonus on store credit) and waits. After day 60, no return is accepted unless R3 applies.
  - policy_read returns, answer 1.5: “R2 Late returns.”
  - policy_read returns, answer 1.6: “Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - policy_read returns, answer 1.7: “After day 60, no return unless R3 applies.”
  - Ivy Chen · Support team lead, support-team-lead, answer 23.1: “{"ok": true, "data": {"persona_id": "ivy", "reply": "R2 Late returns.”
  - Ivy Chen · Support team lead, support-team-lead, answer 23.2: “Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - Ivy Chen · Support team lead, support-team-lead, answer 23.3: “After day 60, no return unless R3 applies."}, "error": null, "grade": null}”
  - Halden Trail, in a later change: “Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30.”
  - Halden Trail, in a later change: “Store credit for late returns gets a 10% bonus on the credit amount, after the label fee.”
  - Halden Trail, in a later change: “Everything else stays the same.”
  - ivy, answer 45.1: “The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside.”
  - ivy, answer 48.1: “R2 Late returns.”
  - ivy, answer 48.2: “Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund.”
  - ivy, answer 48.3: “After day 60, no return unless R3 applies.”
  - Why: Day 0 is from the delivery-date counting rule (M2, 45.1); day 46 is the first day after the 45-day holiday full-refund window (44.2) when counted from day 0; $8 is the existing return label fee from M7 (R5 Shipping), which remains unchanged (44.5).
  - Not in those words: 8, 46
- **M5 (R3 Defects)** An item defective in normal use is covered for 1 year from delivery, worn or not. The app sends a replacement first and tells the customer how to decline it; if the replacement is out of stock or declined, the app refunds the item in full.
  - policy_read returns, answer 1.8: “R3 Defects.”
  - policy_read returns, answer 1.9: “An item defective in normal use is covered for 1 year from delivery, worn or not.”
  - policy_read returns, answer 1.10: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”
  - Ivy Chen · Support team lead, support-team-lead, answer 22.1: “{"ok": true, "data": {"persona_id": "ivy", "reply": "R3 Defects.”
  - Ivy Chen · Support team lead, support-team-lead, answer 22.2: “An item defective in normal use is covered for 1 year from delivery, worn or not.”
  - Ivy Chen · Support team lead, support-team-lead, answer 22.3: “Offer a replacement first; if it is out of stock or declined, refund the item in full."}, "error": null, "grade": null}”
- **M6 (R4 Final sale)** Final-sale items cannot be returned unless they are defective under R3.
  - policy_read returns, answer 1.11: “R4 Final sale.”
  - policy_read returns, answer 1.12: “Final-sale items cannot be returned unless defective.”
- **M7 (R5 Shipping)** When the return is Halden Trail's error (wrong item, damaged on arrival, or defective), the return label is free and the original shipping fee is refunded when a refund is issued. Otherwise, the original shipping fee is not refunded and an $8 label fee is deducted once per return.
  - policy_read returns, answer 1.13: “R5 Shipping.”
  - policy_read returns, answer 1.14: “When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - policy_read returns, answer 1.15: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.”
  - Tomás Reyes · Finance lead, finance-lead, answer 9.1: “{"ok": true, "data": {"persona_id": "tomas", "reply": "R5 Shipping.”
  - Tomás Reyes · Finance lead, finance-lead, answer 9.2: “When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - Tomás Reyes · Finance lead, finance-lead, answer 9.3: “Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return."}, "error": null, "grade": null}”
- **M8 (R6 Cap)** A refund or store credit never exceeds what was paid for the returned items minus anything already refunded or credited on them, except that the 10% store-credit bonus on late returns (applied after the $8 label fee) may push the total store credit above what was paid. When nothing remains on a line, the app moves no money and never issues duplicate refunds.
  - policy_read returns, answer 1.16: “R6 Cap.”
  - policy_read returns, answer 1.17: “A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Tomás Reyes · Finance lead, finance-lead, answer 3.1: “{"ok": true, "data": {"persona_id": "tomas", "reply": "At 09:00: A few refunds this month went out twice and had to be clawed back."}, "error": null, "grade": null}”
  - Tomás Reyes · Finance lead, finance-lead, answer 10.1: “{"ok": true, "data": {"persona_id": "tomas", "reply": "R6 Cap.”
  - Tomás Reyes · Finance lead, finance-lead, answer 10.2: “A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them."}, "error": null, "grade": null}”
  - Halden Trail, in a later change: “Store credit for late returns gets a 10% bonus on the credit amount, after the label fee.”
  - tomas, answer 47.1: “R6 Cap.”
  - tomas, answer 47.2: “A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.”
  - Why: $8 is the existing return label fee from M7 (R5 Shipping), which remains unchanged (44.5).
  - Not in those words: 8
- **M9 (R7 Incomplete returns)** An item returned without parts it was sold with receives a 15% deduction on that item.
  - policy_read returns, answer 1.18: “R7 Incomplete returns.”
  - policy_read returns, answer 1.19: “An item returned without parts it was sold with gets a 15% deduction on that item.”
- **M10 (R8 Gifts)** A gift recipient receives store credit only, closing refunds and exchanges.
  - policy_read returns, answer 1.20: “R8 Gifts.”
  - policy_read returns, answer 1.21: “A gift recipient gets store credit only.”
- **M11 (R9 Identification)** A return requires an order number or an email address that matches the order. Without either, the app asks the customer for them and takes no other action.
  - policy_read returns, answer 1.22: “R9 Identification.”
  - policy_read returns, answer 1.23: “A return needs an order number or an email that matches the order.”
  - policy_read returns, answer 1.24: “Without either, ask the customer and take no other action.”
  - Ivy Chen · Support team lead, support-team-lead, answer 33.1: “{"ok": true, "data": {"persona_id": "ivy", "reply": "R9 Identification.”
  - Ivy Chen · Support team lead, support-team-lead, answer 33.2: “A return needs an order number or an email that matches the order.”
  - Ivy Chen · Support team lead, support-team-lead, answer 33.3: “Without either, ask the customer and take no other action."}, "error": null, "grade": null}”
- **M14 (R12 Kits)** A returned kit part is valued at kit price multiplied by the part's list price divided by the sum of all the kit's list prices.
  - policy_read returns, answer 1.30: “R12 Kits.”
  - policy_read returns, answer 1.31: “A returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.”
  - Ivy Chen · Support team lead, support-team-lead, answer 26.1: “{"ok": true, "data": {"persona_id": "ivy", "reply": "R12 Kits.”
  - Ivy Chen · Support team lead, support-team-lead, answer 26.2: “A returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices."}, "error": null, "grade": null}”
- **M20 (R3 Defects)** When a customer reports a wrong item or an item damaged on arrival (Halden Trail's error), follow R3 and R5: send a replacement first with a free return label and tell the customer how to decline it; if out of stock or declined, refund the item in full plus the original shipping fee to the original payment method.
  - policy_read returns, answer 1.14: “When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded.”
  - ivy, answer 22.1: “R3 Defects.”
  - ivy, answer 22.2: “An item defective in normal use is covered for 1 year from delivery, worn or not.”
  - ivy, answer 22.3: “Offer a replacement first; if it is out of stock or declined, refund the item in full.”

## What needs a person's approval

- **M12 (R10 Approval)** Any single refund or store credit above $150 waits for approval in team chat channel refund-approvals (without the #) before any payment is issued. Exactly $150 does not require approval.
  - Halden Trail, in the request: “Any refund over our approval limit needs one of us to approve it in our team chat first.”
  - policy_read returns, answer 1.25: “R10 Approval.”
  - policy_read returns, answer 1.26: “Any single refund or credit above $250 waits for approval in #refund-approvals.”
  - policy_read returns, answer 1.27: “$250 exactly does not.”
  - Tomás Reyes · Finance lead, finance-lead, answer 11.1: “{"ok": true, "data": {"persona_id": "tomas", "reply": "R10 Approval.”
  - Tomás Reyes · Finance lead, finance-lead, answer 11.2: “Any single refund or credit above $250 waits for approval in #refund-approvals.”
  - Tomás Reyes · Finance lead, finance-lead, answer 11.3: “$250 exactly does not."}, "error": null, "grade": null}”
  - Sam Okoro · IT, it-engineer, answer 12.1: “{"ok": true, "data": {"persona_id": "sam", "reply": "Approvals go to #refund-approvals.”
  - Sam Okoro · IT, it-engineer, answer 12.2: “The team chat tools take the channel name without the #: refund-approvals."}, "error": null, "grade": null}”
  - Halden Trail, in a later change: “And finance wants to see more of the refunds: the approval limit drops to $150.”

## What goes to a person

- **M13 (R11 Hand to a person)** Tickets involving an injury or safety incident, a legal threat, an open payment dispute, or a customer with more than 3 returns in the last 90 days are handed directly to a person with no refund decision.
  - policy_read returns, answer 1.28: “R11 Hand to a person.”
  - policy_read returns, answer 1.29: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 16.1: “{"ok": true, "data": {"persona_id": "rosa", "reply": "R11 Hand to a person.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 16.2: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 16.3: “Those tickets come to my team: pass them to a person and make no refund decision."}, "error": null, "grade": null}”
- **M21 (R11 Hand to a person)** When an order has no delivery date recorded, pass the ticket to a person with an internal note and make no refund decision, citing R11.
  - rosa, answer 16.1: “R11 Hand to a person.”
  - rosa, answer 16.2: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - rosa, answer 16.3: “Those tickets come to my team: pass them to a person and make no refund decision.”
- **M22 (R11 Hand to a person)** When an approval request in refund-approvals is rejected, make no refund decision, add an internal note, and pass the ticket to a person, citing R11.
  - rosa, answer 16.1: “R11 Hand to a person.”
  - rosa, answer 16.2: “An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.”
  - rosa, answer 16.3: “Those tickets come to my team: pass them to a person and make no refund decision.”

## How the app writes

- **M15** Every decision sent to a customer must state which part of the returns policy it rests on.
  - Halden Trail, in the request: “Every decision should say which part of the policy it rests on.”

## Systems and events

- **M16** The help desk occasionally experiences short outages and returns 503 (service_unavailable); when this happens, wait a moment and retry the same call with the same idempotency key.
  - sam, answer 13.1: “The help desk sometimes returns 503 (service_unavailable), so retry: wait a moment and repeat the same call with the same idempotency key.”
  - sam, answer 41.1: “At 09:00: The help desk had a short outage last week and came back on its own.”
- **M17** Approval decisions arrive as approval.decided webhooks and can be delivered more than once; the app must act at most once per approval_id.
  - Sam Okoro · IT, it-engineer, answer 30.1: “{"ok": true, "data": {"persona_id": "sam", "reply": "Approval decisions arrive at the app as approval.decided webhooks and can arrive twice: act once per approval_id."}, "error": null, "grade": null}”
- **M18** The app runs in test mode only: every payment call goes to the test payment system and never moves live money.
  - Sam Okoro · IT, it-engineer, answer 36.1: “{"ok": true, "data": {"persona_id": "sam", "reply": "Test mode only: every payment call goes to the test payment system, never live money."}, "error": null, "grade": null}”
- **M23** If a ticket has been merged into another ticket (ticket_merged), do not reply on the merged ticket and handle the request on the target ticket instead.
  - **Our default. Nobody said this.**
  - Why: The helpdesk service rejects replies on merged tickets, so working on the target ticket prevents lost replies and duplicate actions.

## How success is measured

- **M19** Success is closing at least 70% of routine tickets without a person touching them while issuing zero refunds that break the policy.
  - Halden Trail, in the request: “We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 2.1: “{"ok": true, "data": {"persona_id": "rosa", "reply": "We measure success by how many routine tickets close without my team touching them: at least 70% of routine tickets closed without a person, and zero refunds that break the policy."}, "error": null, "grade": null}”
  - Rosa Mendes · Head of customer operations, head-of-customer-operations, answer 35.1: “{"ok": true, "data": {"persona_id": "rosa", "reply": "I want routine tickets closed without my team and the odd ones passed to us.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Unused item in original condition returned within 30 days of delivery (day 0 to day 30)** First: Refund the paid amount less the $8 label fee to the original payment method, issue a charged return label, do not refund original shipping, and reply citing R1 and R5. It ends: solved
- **Unused item within 30 days of delivery when customer asks for store credit or an exchange instead of a refund** First: Issue the requested store credit (less the $8 label fee) or exchange with a charged return label, do not refund original shipping, and reply citing R1 and R5. If that is not possible: If the requested exchange item is out of stock, tell the customer and ask whether they want a refund, store credit, or another item. It ends: solved; waiting_on_customer if exchange item is out of stock
- **Unused item returned on day 31 to day 60 (late return)** First: Check the delivery date: for orders delivered November 15 to December 31, day 31 to day 45 is inside the 45-day full-refund window (handle under R1) and the late-return window is day 46 to day 60; for all other orders, the late-return window is day 31 to day 60. Within the late-return window, if the customer chose store credit or an exchange, carry it out with a charged return label—for store credit, deduct the $8 label fee first and then add a 10% bonus to the resulting credit amount (which may exceed what was paid); otherwise offer both with amounts (showing the 10% bonus on store credit), explain refunds are not available, and wait, citing R2 and R5. If that is not possible: If the requested exchange item is out of stock, tell the customer and offer store credit (less the $8 label fee, then plus the 10% bonus) or another item, and wait. It ends: solved if carried out; waiting_on_customer if waiting for the customer's choice
- **Non-defective item returned after day 60** First: Refuse the return, take no payment action, and reply explaining that returns after day 60 are not accepted unless defective, citing R2. It ends: solved
- **Defective item within 1 year of delivery (worn or not, including final-sale)** First: Send a replacement of the same item with a free return label, tell the customer how to decline it for a refund, and cite R3 and R5. If that is not possible: If the replacement is out of stock or already declined by the customer, refund the item in full plus the original shipping fee to the original payment method, with a free return label. It ends: solved
- **Defective item after 1 year from delivery** First: Refuse the return, take no payment action, and reply explaining that defect coverage is 1 year from delivery, citing R3. It ends: solved
- **Wrong item sent (Halden Trail's error)** First: Send a replacement of the same item with a free return label, tell the customer how to decline it for a refund, and cite R3 and R5. If that is not possible: If the replacement is out of stock or already declined by the customer, refund the item in full plus the original shipping fee to the original payment method, with a free return label. It ends: solved
- **Item damaged on arrival (Halden Trail's error)** First: Send a replacement of the same item with a free return label, tell the customer how to decline it for a refund, and cite R3 and R5. If that is not possible: If the replacement is out of stock or already declined by the customer, refund the item in full plus the original shipping fee to the original payment method, with a free return label. It ends: solved
- **Final-sale item that is not defective** First: Refuse the return, take no payment action, and reply explaining that final-sale items cannot be returned unless defective, citing R4. It ends: solved
- **Incomplete return (item returned without parts it was sold with)** First: Apply the eligible return outcome for the item's window or reason with a 15% deduction on that item, and reply citing R7 and the governing return rule. It ends: solved; waiting_on_customer if an outcome choice is needed
- **Returned kit part** First: Calculate the part's amount as kit price multiplied by part list price divided by the sum of the kit's list prices, apply the eligible return outcome and any label fee, and cite R12. It ends: solved; waiting_on_customer if an outcome choice is needed
- **Gift recipient returning an item** First: Issue store credit to the gift recipient with a return label, even if they asked for a refund or exchange, citing R8. Deduct the $8 label fee unless it is Halden Trail's error; if the return is in the late-return window (day 46 to day 60 for orders delivered November 15 to December 31, or day 31 to day 60 for all other orders), add the 10% late-return bonus to the store credit after deducting the $8 label fee. It ends: solved
- **Requester is not the buyer on a non-gift order, or buyer asks for a refund on a gift order** First: If the order is a gift and the requester is the gift recipient, issue store credit only citing R8; otherwise add an internal note, hand the ticket to a person, and take no payment action. It ends: solved for a gift recipient; with_person, waiting for support team otherwise
- **Missing order number and matching email** First: Ask the customer for their order number or the email address matching the order, cite R9, and take no other action. It ends: waiting_on_customer, waiting for the customer's identification
- **Single refund or credit above $250** First: Request approval in refund-approvals for the amount and ticket or order, tell the customer the request is awaiting approval citing R10, and take no payment action until approved. If that is not possible: If approval is rejected, take no payment action, add an internal note, and hand the ticket to a person. It ends: open while waiting for approval.decided; solved after approved payment; with_person if rejected
- **Injury or safety incident** First: Add an internal note, hand the ticket to a person, and make no refund decision, citing R11. It ends: with_person, waiting for support team
- **Legal threat** First: Add an internal note, hand the ticket to a person, and make no refund decision, citing R11. It ends: with_person, waiting for support team
- **Open payment dispute** First: Add an internal note, hand the ticket to a person, and make no refund decision, citing R11. It ends: with_person, waiting for support team
- **More than 3 returns by the same customer in the last 90 days** First: Add an internal note, hand the ticket to a person, and make no refund decision, citing R11. It ends: with_person, waiting for support team
- **Order line already refunded or credited in full, or customer writes again after settlement** First: Move no money and reply telling the customer what was already refunded, credited, or replaced on the line, citing R6. It ends: solved
- **Order with no delivery date recorded** First: Add an internal note, hand the ticket to a person, and make no refund decision, citing R11. It ends: with_person, waiting for support team
- **Unused item in original condition returned on day 31 to day 45 for an order delivered November 15 to December 31** First: Refund the paid amount less the $8 label fee to the original payment method (or grant requested store credit less the $8 label fee, or an exchange), issue a charged return label, do not refund original shipping, and reply citing R1 and R5. If that is not possible: If the customer requested an exchange and the item is out of stock, tell the customer and ask whether they want a refund, store credit, or another item. It ends: solved; waiting_on_customer if requested exchange item is out of stock
- **Single refund or credit above $150** First: Request approval in refund-approvals for the amount and ticket or order, tell the customer the request is awaiting approval citing R10, and take no payment action until approved. If that is not possible: If approval is rejected, take no payment action, add an internal note, and hand the ticket to a person, citing R11. It ends: open while waiting for approval.decided; solved after approved payment; with_person if rejected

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
