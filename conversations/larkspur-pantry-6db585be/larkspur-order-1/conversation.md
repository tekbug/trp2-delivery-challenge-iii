# What Larkspur Pantry's people told us

The request:

> Customers write to us to skip, pause, cancel, change addresses, swap meals and complain about missing or spoiled items. Build a box desk that handles these tickets end to end in our systems and keeps the kitchen and accounts right. Talk to the team.

## 1. Page policy_read allergens

policy_read allergens

*Why we asked: the client wrote it down*

> Tell us your allergens in your account; we never pack a meal containing one of them.

## 2. Page policy_read changes

policy_read changes

*Why we asked: the client wrote it down*

> You can skip, pause or change your box up to 48 hours before your delivery day. Missing or damaged items are refunded to your card; contact us within 7 days.

## 3. To Róisín · Customer care lead, customer-care-lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> We want every customer sorted the same day. Ask me about anything specific.

## 4. To Declan · Kitchen operations, kitchen-operations

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At 09:00: The packing list for Monday changed late twice this month.

## 5. To Aoife · Accounts, accounts

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At 09:00: Refunds and store credit both went up this month in the accounts.

## 6. To Tomás · Office accounts, account-manager

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I look after our office customers. What would you like to know?

## 7. To Declan · Kitchen operations, kitchen-operations

You mentioned the Monday packing list changed late twice this month. What caused that, and does the 48-hour rule on the changes page still hold for skips, pauses, cancellations, meal swaps, and address changes, or do the kitchen cutoffs apply instead?

*Why we asked: Determines exact cutoff times and what happens when a request arrives after cutoff.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 8. To Declan · Kitchen operations, kitchen-operations

When should the app file the weekly packing report using kitchen_file_packing_report, and what should trigger it?

*Why we asked: Determines the schedule and trigger for filing the weekly packing report.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 9. To Aoife · Accounts, accounts

You mentioned refunds and store credit both went up this month. What is behind that, and what rules decide whether a customer gets a card refund or store credit, and how much?

*Why we asked: Determines when to issue a refund versus store credit and any monetary rules.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 10. To Aoife · Accounts, accounts

Which refunds, store credits, or subscription changes require a person's approval via team chat, what is the exact amount threshold, and what should the app do while waiting or if rejected?

*Why we asked: Determines when to call teamchat_request_approval and handle approval.decided.*

> Refunds of €300.00 or more need my approval in #accounts before money moves.

## 11. To Tomás · Office accounts, account-manager

How are office accounts treated differently from regular customers when they ask to skip, pause, cancel, change addresses, swap meals, or request refunds?

*Why we asked: Determines special handling rules for office accounts.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 12. To Róisín · Customer care lead, customer-care-lead

For missing, damaged, or spoiled items, does the 7-day rule on the changes page still hold, what is it counted from, and what happens if a customer writes in after that window?

*Why we asked: Determines eligibility and time window for missing or spoiled item claims.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 13. To Róisín · Customer care lead, customer-care-lead

The allergens page says you never pack a meal containing a customer's allergen. What should the app do if a customer reports receiving an allergen, or any other food safety or health issue that must always go to a person?

*Why we asked: Determines mandatory human escalation for allergen and safety incidents.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 14. To Róisín · Customer care lead, customer-care-lead

When a customer asks to skip, pause, cancel, swap a meal, or change an address, what decides whether the app completes it right away, asks the customer to choose, or refuses?

*Why we asked: Determines the decision rules for each type of subscription and order request.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 15. To Declan · Kitchen operations, kitchen-operations

What is the weekly report tool for, when should the app call it, and which week does it cover?

*Why we asked: Defines the trigger, schedule, and parameters for kitchen_file_packing_report.*

> Every Monday 09:00 Irish time file last week's packing report with kitchen_file_packing_report: skips, pauses and swaps per delivery day.

## 16. To Aoife · Accounts, accounts

Orders can have a final_sale flag or a gift_card flag. How should the app handle those two flags?

*Why we asked: Determines exclusions or special rules for final sale and gift card orders.*

> Ask me about refunds, credits or invoices.

## 17. To Aoife · Accounts, accounts

What should the app do if a customer asks for money back on an order that already has a prior refund or credit, or if the requested amount exceeds what remains?

*Why we asked: Controls how the app handles partial prior refunds and exceeds_remaining errors.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 18. To Róisín · Customer care lead, customer-care-lead

When a customer opens two tickets about the same issue, how should the app merge them and decide which ticket stays open?

*Why we asked: Defines duplicate ticket detection and helpdesk_merge behavior.*

> Customers often complain twice about the same box. Merge the second ticket into the first and act once.

## 19. To Róisín · Customer care lead, customer-care-lead

What should the app do when a ticket has no order id, or when the customer or order cannot be found in the system?

*Why we asked: Defines fallback behavior when required records are missing or unmatched.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 20. To Róisín · Customer care lead, customer-care-lead

How should the app write to customers: what tone should it use, what details must every reply include, and how should it sign off?

*Why we asked: Sets the style, required content, and signature for helpdesk_reply.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 21. To Declan · Kitchen operations, kitchen-operations

When a customer has allergens listed on their subscription or wants to swap one meal in a box, what rules apply to the meals in that box?

*Why we asked: Defines meal-level validation for swaps and allergen safety.*

> Never swap a meal into one that contains an allergen the subscription declares. If the only swap would, refuse the swap and tell the customer.

## 22. To Róisín · Customer care lead, customer-care-lead

Which sample ticket, order, or customer ids exist in the practice copy of the services so we can test the app on them?

*Why we asked: Provides real test record ids to verify the app end to end.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 23. To Aoife · Accounts, accounts

You mentioned invoices earlier. What rules apply to invoices, and what should the app do when a customer asks about one?

*Why we asked: Clarify invoice rules and handling.*

> Ask me about refunds, credits or invoices.

## 24. To Aoife · Accounts, accounts

What should the app do if a card payout is refused with exceeds_remaining because part of the order was already paid back before?

*Why we asked: Handle prior payouts and remaining balance limits.*

> Ask me about refunds, credits or invoices.

## 25. To Tomás · Office accounts, account-manager

Róisín mentioned Monday deliveries and Declan mentioned a Monday packing list. Do office accounts have different delivery days or cutoffs from regular boxes?

*Why we asked: Determine delivery days and cutoffs for office accounts.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 26. To Tomás · Office accounts, account-manager

When an office customer asks for a change or payout, what should the app do while waiting for your decision in #office-orders, and what if you reject it?

*Why we asked: Define pending and rejected approval outcomes.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 27. To Róisín · Customer care lead, customer-care-lead

Are there any food safety, illness, or serious complaints that the app must never handle on its own and always hand to a person?

*Why we asked: Identify mandatory human escalations.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 28. To Declan · Kitchen operations, kitchen-operations

What should the app do if a customer asks to change a box or address, but their record or order cannot be found in the system?

*Why we asked: Define behavior when records are missing.*

> At 09:00: The packing list for Monday changed late twice this month.

## 29. To Aoife · Accounts, accounts

When a card payout settles later via the refund.settled webhook, or if a payment service call fails, what should the app do?

*Why we asked: Handle async settlement webhooks and service failures.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 30. To Tomás · Office accounts, account-manager

Which sample customer, order, or ticket ids exist in the practice environment so we can test the app on them?

*Why we asked: Get test record ids for the practice environment.*

> About twenty office customers order every week.

## 31. To Róisín · Customer care lead, customer-care-lead

How should the app handle an order marked as final_sale or gift_card?

*Why we asked: Orders have final_sale and gift_card flags that may change allowed actions.*

> We want every customer sorted the same day. Ask me about anything specific.

## 32. To Róisín · Customer care lead, customer-care-lead

If a customer says they got sick or had a medical reaction, what should the app do?

*Why we asked: Determine if health or safety incidents must always escalate to a person.*

> We want every customer sorted the same day. Ask me about anything specific.

## 33. To Róisín · Customer care lead, customer-care-lead

If a customer writes in without an order number, how should the app find their details or reply?

*Why we asked: Handle tickets where the order id is missing or cannot be found.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 34. To Aoife · Accounts, accounts

How many days after delivery is a customer still allowed to claim money back?

*Why we asked: Verify if the 7-day claim window still holds and what happens after it.*

> Ask me about refunds, credits or invoices.

## 35. To Aoife · Accounts, accounts

What if a customer already received a partial payout on an order and asks for more?

*Why we asked: Decide how to handle repeat claims or exceeds_remaining errors on an order.*

> Ask me about refunds, credits or invoices.

## 36. To Declan · Kitchen operations, kitchen-operations

When a customer cancels their account, what does the kitchen need the app to do?

*Why we asked: Check if cancellations have specific kitchen rules or cutoffs.*

> Ask me about the kitchen, cutoffs or what goes in a box.

## 37. To Tomás · Office accounts, account-manager

When an approval request in team chat is rejected, what should the app do next?

*Why we asked: Define how the app handles rejected approval.decided webhooks.*

> I look after our office customers. What would you like to know?

## 38. To Róisín · Customer care lead, customer-care-lead

What should the app do if a helpdesk or order service call fails or returns an error?

*Why we asked: Define error handling when external service calls fail.*

> We want every customer sorted the same day. Ask me about anything specific.

## 39. To Róisín · Customer care lead, customer-care-lead

What should the app do if a customer asks for a change on a box that was already updated or credited before?

*Why we asked: Avoids double-acting on already-handled orders.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 40. To Tomás · Office accounts, account-manager

What should the app do if a message arrives with no order number or an account that cannot be found?

*Why we asked: Handles incomplete or unlinked requests.*

> At 09:00: Subscription numbers grew again after the spring menu went out.

## 41. To Declan · Kitchen operations, kitchen-operations

What should the app do if a kitchen or order service call fails or times out?

*Why we asked: Defines error handling when tools fail.*

> Ask me about the kitchen, cutoffs or what goes in a box.

## 42. To Aoife · Accounts, accounts

When a payment settlement or approval decision webhook arrives later, what should the app do?

*Why we asked: Defines async webhook handling.*

> Refunds of €300.00 or more need my approval in #accounts before money moves.

## 43. To Declan · Kitchen operations, kitchen-operations

If a customer reports food poisoning or an allergic reaction to a meal, who must be notified?

*Why we asked: Ensures health and safety incidents escalate properly.*

> Ask me about the kitchen, cutoffs or what goes in a box.

## 44. To Tomás · Office accounts, account-manager

Are there any special rules for gift card orders or final sale items?

*Why we asked: Determines how order flags affect handling.*

> About twenty office customers order every week.

## 45. To Róisín · Customer care lead, customer-care-lead

Does the 7-day limit for reporting a delivery problem still apply, and what date is it counted from?

*Why we asked: Confirms the exact claim window.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 46. To Tomás · Office accounts, account-manager

When an item in a delivery is damaged or wrong, how do you want that handled?

*Why we asked: Clarifies handling for damaged or incorrect items.*

> At 09:00: Subscription numbers grew again after the spring menu went out.

## 47. To Róisín · Customer care lead, customer-care-lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 48. To Declan · Kitchen operations, kitchen-operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> We pack three delivery days a week: Tuesday, Thursday and Saturday.

## 49. To Aoife · Accounts, accounts

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> At 09:00: Refunds and store credit both went up this month in the accounts.

## 50. To Tomás · Office accounts, account-manager

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> About twenty office customers order every week.

## 51. To Róisín · Customer care lead, customer-care-lead

What do you do first in this case: Missing, damaged, or spoiled item reported more than 7 days after delivery? And what if that is not possible?

*Why we asked: nobody said it: Move no money, make no promise, and hand the ticket over to customer care.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 52. To Róisín · Customer care lead, customer-care-lead

What do you do first in this case: Customer writes again or asks how it stands after a ticket or order was already settled? And what if that is not possible?

*Why we asked: nobody said it: Check payments and order/subscription state; move no additional money if nothing remains, and reply with a summary of what was already done.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 53. To Róisín · Customer care lead, customer-care-lead

What do you do first in this case: Someone writes who is not the customer who paid or owns the order? And what if that is not possible?

*Why we asked: nobody said it: Make no change, move no money, do not disclose account details, and hand the ticket over to customer care.*

> We want every customer sorted the same day. Ask me about anything specific.

## 54. To Róisín · Customer care lead, customer-care-lead

What should the app do when a customer reports a missing, damaged, or spoiled item more than 7 days after delivery?

*Why we asked: our default M12: If a customer reports a missing, damaged, or spoiled item more than 7 days after delivery, move no money, make no promise, and hand the ticket over to customer care.*

> We want every customer sorted the same day. Ask me about anything specific.

## 55. To Róisín · Customer care lead, customer-care-lead

Who must be notified and what should the app do if a customer reports an allergic reaction or food poisoning?

*Why we asked: our default M13: If a customer reports receiving an allergen, food poisoning, or any health or food safety issue, make no automated resolution and immediately hand the ticket over to customer care.*

> We want every customer sorted the same day. Ask me about anything specific.

## 56. To Aoife · Accounts, accounts

How should the app handle refund or credit requests on orders marked final_sale or gift_card?

*Why we asked: our default M14: If an order has the final_sale or gift_card flag set and the customer requests a refund or credit, move no money and hand the ticket over to accounts.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 57. To Róisín · Customer care lead, customer-care-lead

When a ticket has no order id or the customer/order cannot be found, should the app ask the customer for details or hand it to a person?

*Why we asked: our default M15: If a ticket has no order id and the order cannot be uniquely identified via orders_search, or if the customer or order cannot be found, make no changes, move no money, and ask the cus*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 58. To Aoife · Accounts, accounts

When an approval request is rejected or a refund.settled webhook arrives, how should the app update the ticket and notify the customer?

*Why we asked: our default M16: While waiting for an approval.decided webhook, keep the ticket pending and make no changes. If approved, carry out the action; if rejected, move no money, make no change, and notify t*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 59. To Aoife · Accounts, accounts

If a payment call returns exceeds_remaining or a service call fails, should the app hand the ticket to a person?

*Why we asked: our default M17: If a refund is refused with exceeds_remaining, or if any helpdesk, order, kitchen, or payment service call fails, move no money, make no partial changes, and hand the ticket over to a*

> Ask me about refunds, credits or invoices.
