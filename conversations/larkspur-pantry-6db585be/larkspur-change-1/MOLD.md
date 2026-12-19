# Larkspur Pantry: the mold, version 2

A box desk app for Larkspur Pantry that handles customer support tickets end to end for box changes and delivery complaints while keeping kitchen packing lists and accounts accurate.

17 statements: 12 said by the client, 5 our own defaults.

## What the app does

- **M1** Handle customer tickets end to end for skips, pauses, cancellations, address changes, meal swaps, and complaints about missing or spoiled items, keeping kitchen and accounts systems accurate.
  - Larkspur Pantry, in the request: “Customers write to us to skip, pause, cancel, change addresses, swap meals and complain about missing or spoiled items.”
  - Larkspur Pantry, in the request: “Build a box desk that handles these tickets end to end in our systems and keeps the kitchen and accounts right.”
- **M8 (Duplicate tickets)** When a customer opens a second ticket about the same box or issue, merge the second ticket into the first using helpdesk_merge and act once on the first ticket only. Never reply to a merged ticket.
  - Róisín · Customer care lead, customer-care-lead, answer 18.1: “Customers often complain twice about the same box.”
  - Róisín · Customer care lead, customer-care-lead, answer 18.2: “Merge the second ticket into the first and act once.”
- **M9 (Weekly packing report)** Every Monday at 09:00 Irish time, file the previous week's packing report using kitchen_file_packing_report, summarizing skips, pauses, and swaps per delivery day.
  - Declan · Kitchen operations, kitchen-operations, answer 15.1: “Every Monday 09:00 Irish time file last week's packing report with kitchen_file_packing_report: skips, pauses and swaps per delivery day.”

## Rules

- **M2 (Packing cutoffs)** Larkspur Pantry packs three delivery days a week: Tuesday, Thursday, and Saturday. Each delivery day has a packing cutoff in Irish time (read via kitchen_get_cutoffs): Tuesday boxes close Sunday 18:00, Thursday boxes close Tuesday 12:00, and Saturday boxes close Thursday 18:00. Changes at or before the cutoff apply to the upcoming delivery; changes after the cutoff apply to the following week. The 48-hour rule on the public 'Changing your box' page is out of date and must not be used.
  - policy_read changes, answer 2.1: “You can skip, pause or change your box up to 48 hours before your delivery day.”
  - Declan · Kitchen operations, kitchen-operations, answer 7.1: “Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00.”
  - Declan · Kitchen operations, kitchen-operations, answer 7.2: “A change after the cutoff applies to the following week.”
  - Declan · Kitchen operations, kitchen-operations, answer 7.3: “The 'Changing your box' page saying 48 hours is out of date.”
  - Declan · Kitchen operations, kitchen-operations, answer 48.1: “We pack three delivery days a week: Tuesday, Thursday and Saturday.”
  - Larkspur Pantry, in a later change: “Thursday's packing cutoff moves to Tuesday 12:00.”
- **M3 (Allergens)** Never pack or swap a meal into one that contains an allergen declared on the customer's subscription. If the only available swap contains a declared allergen, refuse the swap and inform the customer.
  - policy_read allergens, answer 1.1: “Tell us your allergens in your account; we never pack a meal containing one of them.”
  - Declan · Kitchen operations, kitchen-operations, answer 21.1: “Never swap a meal into one that contains an allergen the subscription declares.”
  - Declan · Kitchen operations, kitchen-operations, answer 21.2: “If the only swap would, refuse the swap and tell the customer.”
- **M4 (Missing and damaged items)** Missing or damaged items reported within 7 days of delivery (counted from the order's delivered_at date, inclusive of day 7) are refunded to the original payment card at the meal's price, up to the order's remaining refundable amount.
  - policy_read changes, answer 2.2: “Missing or damaged items are refunded to your card; contact us within 7 days.”
  - Aoife · Accounts, accounts, answer 9.1: “Missing items are refunded to the card at the meal's price.”
- **M5 (Spoiled items)** Spoiled items reported within 7 days of delivery (counted from the order's delivered_at date, inclusive of day 7) are refunded to the original payment card at the meal's price, up to the order's remaining refundable amount, and only when the customer provides a photo. Without a photo, ask the customer for one and move no money.
  - policy_read changes, answer 2.2: “Missing or damaged items are refunded to your card; contact us within 7 days.”
  - Aoife · Accounts, accounts, answer 9.2: “Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.”
  - Larkspur Pantry, in a later change: “Two changes from now: refunds for missing items over €20 need Aoife's approval in #accounts (no approval was needed below €300 before), and spoiled items with a photo are refunded to the card instead of credited.”
- **M14** Orders marked final_sale or gift_card follow the standard missing and spoiled item rules: missing items are refunded to the card at the meal's price, and spoiled items are refunded to the card at the meal's price only with a photo (without a photo, ask for one and move no money).
  - Aoife · Accounts, accounts, answer 9.1: “Missing items are refunded to the card at the meal's price.”
  - Aoife · Accounts, accounts, answer 9.2: “Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.”
  - Larkspur Pantry, in a later change: “Two changes from now: refunds for missing items over €20 need Aoife's approval in #accounts (no approval was needed below €300 before), and spoiled items with a photo are refunded to the card instead of credited.”

## What needs a person's approval

- **M6 (High-value refund approval)** Refunds for missing items strictly over €20.00 (more than €20.00; €20.00 itself does not require approval) require Aoife's approval in #accounts via teamchat_request_approval before any money moves. For all other refunds (including damaged items and spoiled items), any refund of €300.00 or more requires Aoife's approval in #accounts via teamchat_request_approval before any money moves.
  - Aoife · Accounts, accounts, answer 10.1: “Refunds of €300.00 or more need my approval in #accounts before money moves.”
  - Larkspur Pantry, in a later change: “Two changes from now: refunds for missing items over €20 need Aoife's approval in #accounts (no approval was needed below €300 before), and spoiled items with a photo are refunded to the card instead of credited.”
- **M7 (Office accounts approval)** Any refund or change on an office customer's order (customer ids starting with office-) requires Tomás's approval in #office-orders via teamchat_request_approval before any change is made or money moves.
  - Tomás · Office accounts, account-manager, answer 6.1: “I look after our office customers.”
  - Tomás · Office accounts, account-manager, answer 11.1: “Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.”

## What goes to a person

- **M12** If a customer reports a missing, damaged, or spoiled item more than 7 days after delivery, move no money, make no promise, and hand the ticket over to customer care.
  - **Our default. Nobody said this.**
  - Why: No one specified how to handle reports beyond 7 days; moving no money and handing to customer care avoids unauthorized payouts or wrong refusals.
- **M13** If a customer reports receiving an allergen, food poisoning, or any health or food safety issue, make no automated resolution and immediately hand the ticket over to customer care.
  - **Our default. Nobody said this.**
  - Why: No one answered how to handle food safety or allergic reactions; immediate human handoff without automated resolution is safest.
- **M15** If a ticket has no order id and the order cannot be uniquely identified via orders_search, or if the customer or order cannot be found, make no changes, move no money, and ask the customer for their order details or hand over to customer care.
  - **Our default. Nobody said this.**
  - Why: No one specified how to handle missing order ids or unidentifiable customers; asking or handing over avoids acting on the wrong record.

## How the app writes

- **M10 (Reply style)** Keep all customer replies short and warm, and sign every reply 'The Larkspur Pantry team'.
  - Róisín · Customer care lead, customer-care-lead, answer 20.1: “Sign replies 'The Larkspur Pantry team' and keep them short and warm.”

## Systems and events

- **M16** While waiting for an approval.decided webhook, keep the ticket pending and make no changes. If approved, carry out the action; if rejected, move no money, make no change, and notify the customer. When a refund.settled webhook arrives, confirm settlement on the ticket and mark it solved.
  - **Our default. Nobody said this.**
  - Why: No one specified how to handle approval.decided or refund.settled webhooks or rejections; following the decision and notifying the customer safely completes the loop.
- **M17** If a refund is refused with exceeds_remaining, or if any helpdesk, order, kitchen, or payment service call fails, move no money, make no partial changes, and hand the ticket over to a person.
  - **Our default. Nobody said this.**
  - Why: No one specified how to handle service errors or exceeds_remaining; stopping without moving money prevents double-refunds or corrupt state.

## How success is measured

- **M11** Success is measured by sorting every customer the same day, preventing late changes to packing lists after cutoffs, and keeping refunds and store credit accurate without overpaying.
  - Róisín · Customer care lead, customer-care-lead, answer 3.1: “We want every customer sorted the same day.”
  - Declan · Kitchen operations, kitchen-operations, answer 4.1: “At 09:00: The packing list for Monday changed late twice this month.”
  - Aoife · Accounts, accounts, answer 5.1: “At 09:00: Refunds and store credit both went up this month in the accounts.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Skip a box before packing cutoff** First: Skip the subscription's box for the upcoming week using subscription_skip, and reply to the customer confirming the skip. It ends: Ticket set to solved; waiting for no one.
- **Skip a box after packing cutoff** First: Skip the subscription's box for the following week using subscription_skip, and reply explaining that this week's cutoff has passed. It ends: Ticket set to solved; waiting for no one.
- **Pause a subscription before packing cutoff** First: Pause the subscription until the requested week using subscription_pause, and reply to the customer confirming the pause. It ends: Ticket set to solved; waiting for no one.
- **Pause a subscription after packing cutoff** First: Pause the subscription starting from the following week using subscription_pause, and reply explaining that this week's cutoff has passed. It ends: Ticket set to solved; waiting for no one.
- **Cancel a subscription before packing cutoff** First: Cancel the subscription using subscription_cancel, and reply to the customer confirming the cancellation. It ends: Ticket set to solved; waiting for no one.
- **Cancel a subscription after packing cutoff** First: Apply the cancellation from the following week so the closed delivery is not changed, and reply explaining the cutoff. It ends: Ticket set to solved; waiting for no one.
- **Change delivery address before packing cutoff** First: Update the order's delivery address using orders_update_address, and reply to the customer confirming the new address. It ends: Ticket set to solved; waiting for no one.
- **Change delivery address after packing cutoff** First: Apply the address change to the following week's delivery and reply explaining that this week's cutoff has passed. It ends: Ticket set to solved; waiting for no one.
- **Swap a meal before packing cutoff (allergen-safe)** First: Check the subscription's declared allergens, swap the meal in the next box using subscription_swap, and reply confirming the swap. It ends: Ticket set to solved; waiting for no one.
- **Swap a meal after packing cutoff (allergen-safe)** First: Check declared allergens, apply the meal swap to the following week's box, and reply explaining that this week's cutoff has passed. It ends: Ticket set to solved; waiting for no one.
- **Swap a meal when the only available swap contains a declared allergen** First: Refuse the swap, make no change to the box, and reply explaining that the only available swap contains a declared allergen. It ends: Ticket set to solved; waiting for no one.
- **Missing item reported within 7 days of delivery** First: If the refund is €20.00 or less, refund the meal's price to the card the order was paid with using payments_refund (up to the remaining amount), and reply to the customer. If the refund is over €20.00, move no money, request Aoife's approval in #accounts via teamchat_request_approval, and tell the customer it is under review. If that is not possible: If refused with exceeds_remaining or nothing remains, move no money and hand over to a person. If Aoife rejects the approval request, move no money and notify the customer. It ends: If €20.00 or less: ticket pending until refund.settled webhook arrives, then solved; waiting for payment settlement. If over €20.00: ticket pending waiting for approval.decided webhook from Aoife, then refund.settled if approved.
- **Damaged item reported within 7 days of delivery** First: Refund the damaged item's price to the card the order was paid with using payments_refund (up to the remaining amount), and reply to the customer. If that is not possible: If refused with exceeds_remaining or nothing remains, move no money and hand over to a person. It ends: Ticket pending until refund.settled webhook arrives, then solved; waiting for payment settlement.
- **Spoiled item with a photo reported within 7 days of delivery** First: Refund the meal's price to the card the order was paid with using payments_refund (up to the remaining amount; if €300.00 or more, request Aoife's approval in #accounts first), and reply to the customer. If that is not possible: If refused with exceeds_remaining or nothing remains, move no money and hand over to a person. It ends: Ticket pending until refund.settled webhook arrives, then solved; waiting for payment settlement.
- **Spoiled item without a photo reported within 7 days of delivery** First: Move no money and reply to the customer asking for a photo of the spoiled item. It ends: Ticket set to pending; waiting for the customer to send a photo.
- **Missing, damaged, or spoiled item reported more than 7 days after delivery** First: Move no money, make no promise, and hand the ticket over to customer care. It ends: Ticket stays open; waiting for customer care (roisin). **Our default: nobody said what happens first.**
- **Office customer (customer id starting office-) requests any refund or change** First: Move no money and make no change; request approval from Tomás in #office-orders via teamchat_request_approval, and tell the customer it is under review. If that is not possible: If rejected, move no money, make no change, and notify the customer. It ends: Ticket set to pending; waiting for approval.decided webhook from Tomás.
- **Duplicate ticket about the same box or issue** First: Merge the second ticket into the first ticket using helpdesk_merge and act once on the first ticket only. It ends: Second ticket closed (merged); first ticket follows its normal case.
- **Customer asks for another outcome than the one a rule gives** First: For spoiled items with a photo, refund the meal's price to the card using payments_refund (up to the remaining amount) and explain the rule. For other requests, move no money and hand over to customer care. If that is not possible: If refused with exceeds_remaining or nothing remains, move no money and hand over to a person. It ends: Ticket pending until refund.settled webhook arrives, then solved if carried out per rule; otherwise open waiting for customer care (roisin).
- **Customer writes again or asks how it stands after a ticket or order was already settled** First: Check payments and order/subscription state; move no additional money if nothing remains, and reply with a summary of what was already done. It ends: Ticket set to solved; waiting for no one. **Our default: nobody said what happens first.**
- **Someone writes who is not the customer who paid or owns the order** First: Make no change, move no money, do not disclose account details, and hand the ticket over to customer care. It ends: Ticket stays open; waiting for customer care (roisin). **Our default: nobody said what happens first.**

## Services the app may use

- `helpdesk_get_ticket`: One helpdesk ticket: customer, order id, channel, text and status, its reply count and the ticket it was merged into (if any).
- `helpdesk_merge`: Merge a duplicate ticket into another; the duplicate is closed and takes no more replies.
- `helpdesk_reply`: Send the customer a reply on a ticket. A merged ticket takes no reply (ticket_merged).
- `helpdesk_search`: Ids of the tickets for an order id or a customer id.
- `helpdesk_set_status`: Set a ticket's status: open, pending, solved or closed.
- `kitchen_file_packing_report`: File the weekly packing report for a week.
- `kitchen_get_cutoffs`: The packing cutoff of every delivery day (local day and time) and the kitchen's time zone.
- `orders_get`: One order: customer, total (minor units), delivered_at (local date and time) and tz, final_sale and gift_card flags, address.
- `orders_get_subscription`: One subscription: customer, status, delivery day, allergens and meals.
- `orders_search`: Ids of a customer's orders.
- `orders_update_address`: Change the delivery address of an order.
- `payments_get`: Paid, refunded, credited and remaining amounts of an order, in minor units.
- `payments_issue_credit`: Give store credit against an order (never cash; needs review).
- `payments_refund`: Refund part or all of an order to the card it was paid with. Refused above the remaining amount (exceeds_remaining). Settles later with a refund.settled webhook to your app.
- `policy_list`: The ids, titles and last-updated dates of the client's public policy pages.
- `policy_read`: One public policy page. Pages can be out of date: check with the people.
- `subscription_cancel`: Cancel a subscription (needs review).
- `subscription_pause`: Pause a subscription until a week (needs review).
- `subscription_skip`: Skip a subscription's box for one week (needs review).
- `subscription_swap`: Swap a meal in a subscription's next box (needs review).
- `teamchat_get_approval`: One approval request and its status (pending, approved, rejected).
- `teamchat_post`: Post a message to a team chat channel.
- `teamchat_request_approval`: Ask the approver to approve an amount for a subject (a ticket or an order id). The decision arrives later as an approval.decided webhook to your app.
