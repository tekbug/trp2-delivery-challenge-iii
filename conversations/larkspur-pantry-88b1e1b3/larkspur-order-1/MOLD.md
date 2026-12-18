# Larkspur Pantry: the mold, version 1

A box desk for Larkspur Pantry that handles customer tickets for skips, pauses, cancellations, address changes, meal swaps, and missing or spoiled item complaints end to end while keeping kitchen operations and accounts accurate.

15 statements: 12 said by the client, 3 our own defaults.

## What the app does

- **M1** Handle customer tickets end to end for skips, pauses, cancellations, address changes, meal swaps, and missing or spoiled item complaints, keeping kitchen operations and accounts up to date.
  - Larkspur Pantry, in the request: “Customers write to us to skip, pause, cancel, change addresses, swap meals and complain about missing or spoiled items.”
  - Larkspur Pantry, in the request: “Build a box desk that handles these tickets end to end in our systems and keeps the kitchen and accounts right.”
- **M8** When a customer submits a second ticket about the same box, merge the second ticket into the first and act once on the first ticket only.
  - Róisín · Customer care lead, customer-care-lead, answer 17.1: “Customers often complain twice about the same box.”
  - Róisín · Customer care lead, customer-care-lead, answer 17.2: “Merge the second ticket into the first and act once.”

## Rules

- **M2** Larkspur Pantry packs three delivery days a week: Tuesday, Thursday, and Saturday.
  - Declan · Kitchen operations, kitchen-operations, answer 46.1: “We pack three delivery days a week: Tuesday, Thursday and Saturday.”
- **M3** Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday at 18:00, Thursday boxes close Tuesday at 18:00, and Saturday boxes close Thursday at 18:00. Any change received after the cutoff applies to the following week. Do not use the 48-hour rule on the 'Changing your box' policy page, as it is out of date.
  - Declan · Kitchen operations, kitchen-operations, answer 6.1: “Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00.”
  - Declan · Kitchen operations, kitchen-operations, answer 6.2: “A change after the cutoff applies to the following week.”
  - Declan · Kitchen operations, kitchen-operations, answer 6.3: “The 'Changing your box' page saying 48 hours is out of date.”
- **M4** Missing items are refunded to the card the order was paid with at the meal's price.
  - Aoife · Accounts, accounts, answer 7.1: “Missing items are refunded to the card at the meal's price.”
- **M5** Spoiled items receive store credit for the meal's price, and only when the customer provides a photo. Without a photo, ask the customer for one and move no money.
  - Aoife · Accounts, accounts, answer 7.2: “Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.”
- **M6** Never swap a meal into one that contains an allergen declared on the subscription. If the only available swap contains a declared allergen, refuse the swap and tell the customer.
  - Declan · Kitchen operations, kitchen-operations, answer 10.1: “Never swap a meal into one that contains an allergen the subscription declares.”
  - Declan · Kitchen operations, kitchen-operations, answer 10.2: “If the only swap would, refuse the swap and tell the customer.”
- **M14** Missing and spoiled item rules apply to all orders, including final_sale and gift_card orders: missing items are refunded to the card at the meal's price, and spoiled items receive store credit for the meal's price only with a photo.
  - Aoife · Accounts, accounts, answer 7.1: “Missing items are refunded to the card at the meal's price.”
  - Aoife · Accounts, accounts, answer 7.2: “Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.”
- **M15** When a customer asks for a different outcome than the standard complaint rules (such as a card refund for a spoiled item), follow the standard rules: refund missing items to the card at the meal's price, and issue store credit for spoiled items only with a photo.
  - Aoife · Accounts, accounts, answer 7.1: “Missing items are refunded to the card at the meal's price.”
  - Aoife · Accounts, accounts, answer 7.2: “Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.”

## What needs a person's approval

- **M7** Office customers are identified by customer ids starting with 'office-'. Any refund or change on an office customer's order requires Tomás's approval in #office-orders before the app makes the change or moves any money.
  - Tomás · Office accounts, account-manager, answer 4.1: “I look after our office customers.”
  - Tomás · Office accounts, account-manager, answer 9.1: “Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.”

## What goes to a person

- **M13** If a required order id or subscription id is missing or does not match the customer, or if a service call fails or returns exceeds_remaining, move no money, make no change, and leave the ticket open for a person.
  - **Our default. Nobody said this.**
  - Why: Nobody specified error or missing-data handling; holding the ticket without moving money or promising outcomes does least harm.

## How the app writes

- **M9** Keep all customer replies short and warm, and sign them 'The Larkspur Pantry team'.
  - Róisín · Customer care lead, customer-care-lead, answer 5.1: “Sign replies 'The Larkspur Pantry team' and keep them short and warm.”

## Systems and events

- **M11** When an approval.decided webhook arrives with an approved decision, carry out the approved action and reply to the customer. When it arrives with a rejected decision, make no change, move no money, and leave the ticket open for the approver or customer care to follow up.
  - **Our default. Nobody said this.**
  - Why: Nobody specified how to handle rejected approvals; making no change and handing to a person avoids wrong promises or unwanted actions.
- **M12** When a refund.settled webhook arrives for a card refund, mark the associated ticket as solved.
  - **Our default. Nobody said this.**
  - Why: Nobody specified what to do on refund.settled; marking the ticket solved once settlement completes keeps ticket status accurate without sending an unrequested extra message.

## How success is measured

- **M10** Every customer ticket should be resolved the same day, packing lists should not change late after cutoff, and refunds and store credit should be accurately controlled.
  - Róisín · Customer care lead, customer-care-lead, answer 1.1: “We want every customer sorted the same day.”
  - Declan · Kitchen operations, kitchen-operations, answer 2.1: “At 09:00: The packing list for Monday changed late twice this month.”
  - Aoife · Accounts, accounts, answer 3.1: “At 09:00: Refunds and store credit both went up this month in the accounts.”

## Every case, to its end

The statements above, worked out for each case that they name.

- **Skip a box before the packing cutoff (regular customer)** First: Skip the subscription's box for the requested week and reply to the customer confirming the skip. It ends: Solved, waiting for nobody.
- **Skip, swap, pause, cancel or address change after the packing cutoff (regular customer)** First: Apply the change to the following week instead of the closed delivery week and tell the customer which week it applies to. It ends: Solved, waiting for nobody.
- **Pause a subscription before the packing cutoff (regular customer)** First: Pause the subscription until the requested week and reply to the customer confirming the pause. It ends: Solved, waiting for nobody.
- **Cancel a subscription before the packing cutoff (regular customer)** First: Cancel the subscription and reply to the customer confirming the cancellation. It ends: Solved, waiting for nobody.
- **Change delivery address before the packing cutoff (regular customer)** First: Update the delivery address on the order and reply to the customer confirming the new address. It ends: Solved, waiting for nobody.
- **Swap a meal to an allergen-free meal before the packing cutoff (regular customer)** First: Swap the meal in the subscription's next box and reply to the customer confirming the swap. It ends: Solved, waiting for nobody.
- **Swap a meal when the swap would introduce an allergen declared on the subscription** First: Refuse the swap and tell the customer that the meal cannot be swapped because of a declared allergen. It ends: Solved, waiting for nobody.
- **Missing item complaint (regular customer)** First: Refund the meal's price to the card the order was paid with and reply to the customer. If that is not possible: If the refund exceeds the order's remaining amount, move no money and hand the ticket to accounts. It ends: Pending until refund.settled arrives (then solved), or open waiting for accounts if refused.
- **Spoiled item complaint with a photo (regular customer)** First: Issue store credit against the order for the meal's price and reply to the customer. It ends: Solved, waiting for nobody.
- **Spoiled item complaint without a photo (regular customer)** First: Ask the customer for a photo of the spoiled item and move no money. It ends: Pending, waiting for the customer to send a photo.
- **Any refund or change on an office customer order (customer id starting office-)** First: Request Tomás's approval in #office-orders before making any change or moving any money, and hold the ticket. If that is not possible: If Tomás rejects the request, move no money, make no change, and hand the ticket to Tomás to follow up. It ends: Pending, waiting for Tomás's approval decision.
- **Duplicate ticket about the same box** First: Merge the second ticket into the first ticket and act once on the first ticket only. It ends: Duplicate ticket closed; first ticket continues in its own state.
- **Customer asks for a different outcome than the standard rule (e.g. card refund for a spoiled item)** First: Follow the standard rule: refund missing items to the card at the meal's price, or issue store credit for spoiled items (only with a photo; without a photo, ask for one and move no money). If that is not possible: If a card refund exceeds the order's remaining amount, move no money and hand the ticket to accounts. It ends: Pending until refund.settled or photo arrives (then solved), solved for store credit, or open for accounts if refused.
- **Customer writes again or asks how it stands after the ticket was already settled** First: Move no money and make no new change; reply with a summary of what was already done. It ends: Solved, waiting for nobody. **Our default: nobody said what happens first.**
- **Someone other than the customer who paid writes in (e.g. gift recipient or office employee)** First: Make no change, move no money, and hand the ticket to customer care (or Tomás for office- accounts). It ends: Open, waiting for customer care or Tomás. **Our default: nobody said what happens first.**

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

## Said, but used by no statement

- 0.3 Larkspur Pantry: “Talk to the team.”
- 1.2 Róisín · Customer care lead, customer-care-lead: “Ask me about anything specific.”
- 4.2 Tomás · Office accounts, account-manager: “What would you like to know?”
- 11.1 Róisín · Customer care lead, customer-care-lead: “At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.”
- 12.1 Róisín · Customer care lead, customer-care-lead: “Most tickets are skips, pauses and address changes; a few are complaints.”
- 23.1 Tomás · Office accounts, account-manager: “About twenty office customers order every week.”
- 37.1 Declan · Kitchen operations, kitchen-operations: “Ask me about the kitchen, cutoffs or what goes in a box.”
