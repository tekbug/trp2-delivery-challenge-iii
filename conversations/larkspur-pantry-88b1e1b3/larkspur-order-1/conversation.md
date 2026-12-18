# What Larkspur Pantry's people told us

The request:

> Customers write to us to skip, pause, cancel, change addresses, swap meals and complain about missing or spoiled items. Build a box desk that handles these tickets end to end in our systems and keeps the kitchen and accounts right. Talk to the team.

## 1. To Róisín · Customer care lead, customer-care-lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> We want every customer sorted the same day. Ask me about anything specific.

## 2. To Declan · Kitchen operations, kitchen-operations

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At 09:00: The packing list for Monday changed late twice this month.

## 3. To Aoife · Accounts, accounts

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At 09:00: Refunds and store credit both went up this month in the accounts.

## 4. To Tomás · Office accounts, account-manager

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I look after our office customers. What would you like to know?

## 5. To Róisín · Customer care lead, customer-care-lead

Take the ticket types customers write in about — skip, pause, cancel, address change, meal swap, missing or spoiled items. For each one, what outcome should the app produce by itself (e.g. do the action and reply, do the action and ask for approval, or always ask us first)?

*Why we asked: The app's whole decision table depends on which outcomes are automatic.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 6. To Declan · Kitchen operations, kitchen-operations

The packing cutoffs tell me the last time a change to a box can be made. When a skip, swap or cancel request arrives after the cutoff for a delivery day, what should happen — is it applied to the following week, refused, or does it depend on the request type?

*Why we asked: Every same-day change has to be checked against the cutoff for that delivery day.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 7. To Aoife · Accounts, accounts

When an item is missing or spoiled, what money should the customer get — a refund to card, store credit, or a choice? Are there caps per order or limits on how much, and who decides the amount?

*Why we asked: Choosing between refund and credit, and amounts, is the core money decision.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 8. To Aoife · Accounts, accounts

If an order was already partly refunded or credited before (e.g. a prior complaint on the same order), what happens when a new complaint or request comes in — is there a remaining-balance rule or a one-time rule?

*Why we asked: The app must know what to do when payments already show partial activity.*

> At 09:00: Refunds and store credit both went up this month in the accounts.

## 9. To Tomás · Office accounts, account-manager

Are office or business customers you look after treated differently from regular customers for skips, pauses, cancels, refunds or address changes? What about gifts — where someone other than the account holder writes in?

*Why we asked: Different rules by account type or requester change how tickets are handled.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 10. To Declan · Kitchen operations, kitchen-operations

Are there any goods or delivery situations treated specially or excluded — e.g. final-sale items, gift-card orders, specific delivery days or allergen-restricted boxes — that change what the app can skip, swap or refund?

*Why we asked: Orders carry final_sale and gift_card flags; the app must know what those change.*

> Never swap a meal into one that contains an allergen the subscription declares. If the only swap would, refuse the swap and tell the customer.

## 11. To Róisín · Customer care lead, customer-care-lead

When a subscription has multiple meals in a box and a customer complains about one meal or wants to swap one, what happens to the rest of the box and to the price for that week?

*Why we asked: Swap and complaint handling must know whether one part affects the whole box.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 12. To Róisín · Customer care lead, customer-care-lead

For complaints about spoiled or damaged items, what evidence should the app ask for (photos?), and what decides between replacement, refund or credit — the customer, us, or a fixed rule?

*Why we asked: This is the most judgement-heavy request type; the app needs its decision rule.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 13. To Róisín · Customer care lead, customer-care-lead

What must this app always hand to a person rather than decide itself? For example: angry or threatening tickets, legal or safety complaints, allergen mistakes, or anything else you always want a human to see — name the kinds.

*Why we asked: Decides which tickets the app routes to humans instead of handling end to end.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 14. To Róisín · Customer care lead, customer-care-lead

When a refund, credit or subscription change needs approval, where is it asked (which channel, which approver) and how much detail should the request include — ticket id, order id, amount, reason?

*Why we asked: Determines how the app calls teamchat_request_approval and what it puts in the request.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 15. To Aoife · Accounts, accounts

If a refund or credit amount needs your approval, what happens while we wait for the decision — do we tell the customer, and what if no decision ever comes back? Also, who approves credits when you are away?

*Why we asked: Sets pending behavior for amounts needing review and fallback approver.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 16. To Róisín · Customer care lead, customer-care-lead

When the app can't find something it needs — no order id on the ticket, the order id doesn't match the customer, or the subscription id is missing — what should it do: ask the customer, ask us, or leave the ticket open?

*Why we asked: Defines handling for tickets lacking order or customer matching.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 17. To Róisín · Customer care lead, customer-care-lead

The same customer sometimes writes twice about the same thing — email and chat, or two emails. When a duplicate skip/pause/complaint ticket arrives, should the app merge it automatically, and when: same order id, same day, same text?

*Why we asked: Decides when the app uses helpdesk_merge and what counts as a duplicate.*

> Customers often complain twice about the same box. Merge the second ticket into the first and act once.

## 18. To Róisín · Customer care lead, customer-care-lead

If a customer asks for the same thing twice after we already did it — e.g. skip the same week twice, or refund the same spoiled meal again — what should happen?

*Why we asked: Prevents double actions when the request repeats.*

> Customers often complain twice about the same box. Merge the second ticket into the first and act once.

## 19. To Róisín · Customer care lead, customer-care-lead

What reply tone and contents does every customer message need — beyond short, warm, signed 'The Larkspur Pantry team'? Must we name the action taken, the next delivery date, or the amount in every reply?

*Why we asked: Sets the template for helpdesk_reply in every outcome.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 20. To Róisín · Customer care lead, customer-care-lead

When we act on a ticket (skip, pause, refund) but the service call fails or times out — say the payments or subscription service is down — what should the app do: retry, tell the customer, or hold the ticket for us?

*Why we asked: Defines error handling for failed service calls during live tickets.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 21. To Declan · Kitchen operations, kitchen-operations

Besides customer tickets, which events come to this app — I know of the weekly packing report and the packing cutoffs. What starts the weekly packing report, which week it covers, and what should the app do with it and send you when it files it?

*Why we asked: The app files the weekly packing report; it must know when and what it contains.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 22. To Aoife · Accounts, accounts

A card refund settles later with a refund.settled webhook to the app. What should the app do when that arrives — reply to the customer, close the ticket, nothing? And what if it never arrives: how long do we wait, and what then?

*Why we asked: Decides what the app does on the settled event and when to chase a stuck refund.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 23. To Tomás · Office accounts, account-manager

When approval.decided comes back (approved or rejected), what should the app do in each case — for an approved refund or credit, and for a rejected one? Who tells the customer, and what does it say on a rejection?

*Why we asked: The app must finish the action and reply based on the decision webhook.*

> About twenty office customers order every week.

## 24. To Róisín · Customer care lead, customer-care-lead

The practice copy of the services holds records for trying the app out. Which ticket ids, order ids, subscription ids and customer ids are in it — can you name some I should test with, covering skips, complaints and office orders?

*Why we asked: The app needs real practice ids to be tried before it goes live.*

> Most tickets are skips, pauses and address changes; a few are complaints.

## 25. To Declan · Kitchen operations, kitchen-operations

When a skip, swap or cancel lands after the cutoff and applies to the following week: does the customer get told which week it applies to, and is there a point where even the following week is impossible — e.g. the subscription ends or is paused that week?

*Why we asked: The app must know what reply and action to give for each post-cutoff case.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 26. To Tomás · Office accounts, account-manager

For office customers, the approval goes in #office-orders. How much detail does the request need (ticket id, order id, amount, reason), and while it is pending: does the customer get any reply, or nothing until you decide? What if you never decide?

*Why we asked: Determines the approval request contents and the pending-state handling for office orders.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 27. To Declan · Kitchen operations, kitchen-operations

If a subscription is paused or already cancelled and a skip or swap request arrives for it, what should the app do — refuse, re-activate, or hand it to us? And what happens to a swap request when the next box is already packed?

*Why we asked: Covers request types on subscriptions that are paused or cancelled.*

> Never swap a meal into one that contains an allergen the subscription declares. If the only swap would, refuse the swap and tell the customer.

## 28. To Aoife · Accounts, accounts

On complaints: is there a cap or total limit on refunds and credits for one order once parts of it were already refunded or credited — e.g. is it the remaining amount on the order, or a one-complaint-per-item rule? If the meal's price would take the total past what was paid, what happens?

*Why we asked: The app must stop money being issued beyond the right limit on repeat complaints.*

> At 09:00: Refunds and store credit both went up this month in the accounts.

## 29. To Róisín · Customer care lead, customer-care-lead

Take a plain skip request that arrives before the cutoff, with the subscription id and week clear on the ticket. Should the app skip the box and send the reply on its own, or does that always go through one of you? Same question for a plain address change on an order.

*Why we asked: Decides whether the app can act autonomously on the most common ticket types or must hold them for a person.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 30. To Aoife · Accounts, accounts

On refunds and credits: is there an amount up to which the app can issue them without any approval, and above which it must ask? Name the exact limit and who approves on payments_issue_credit and card refunds when you are away.

*Why we asked: Sets the threshold that decides automatic vs approval-required for refunds and credits.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 31. To Aoife · Accounts, accounts

Orders carry final_sale and gift_card flags. What do those flags change for refunds and store credits — can a final-sale order be refunded for missing or spoiled items, and is a gift-card order treated differently?

*Why we asked: The app must know what to do when orders_get returns these flags before issuing money.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 32. To Declan · Kitchen operations, kitchen-operations

When a customer swaps one meal in a box with several meals: does the price of the week's box change, and if the new meal costs more or less, who pays or is credited? What happens to the rest of the box's meals?

*Why we asked: A swap changes one part of a box; the app needs a rule for price difference and the untouched meals.*

> At 09:00: The packing list for Monday changed late twice this month.

## 33. To Aoife · Accounts, accounts

If a refund or credit for the same meal on the same order was already issued and the customer writes in again asking for it, what should happen — refuse, refer to remaining amount, or send it to you?

*Why we asked: Decides the app's behaviour on a duplicate money request for the same already-remedied item.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 34. To Tomás · Office accounts, account-manager

For office customers beyond the approval rule: are there kinds of tickets on office orders you always want to see yourself — e.g. cancels, address changes, anything from someone outside the office account writing in? Name them.

*Why we asked: Defines which office tickets must be routed to a person rather than handled or replied to by the app.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 35. To Declan · Kitchen operations, kitchen-operations

If a subscription or payments service call fails or times out while the app is acting on a ticket, what should happen — retry, hold for someone, or tell the customer? And what happens to the packing report if filing it fails?

*Why we asked: The app runs live; it needs a defined behaviour when a service in the list is down.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 36. To Tomás · Office accounts, account-manager

The practice copy of the systems holds records for trying the app. Can you name some customer, order and ticket ids in it — a few office ones and a few regular ones, including a complaint and a skip — so we can test against real-shaped records?

*Why we asked: Testing the app before it goes live depends on knowing which practice records exist.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 37. To Declan · Kitchen operations, kitchen-operations

Skip, pause and cancel are all marked 'needs review' in our systems. Who reviews those for a regular (non-office) customer — you, Róisín, accounts — and does the app request that approval via teamchat, or is it only refunds and credits that go through approval? What does the app do while it waits?

*Why we asked: The app must know whether every subscription action needs an approval request and who it goes to.*

> Ask me about the kitchen, cutoffs or what goes in a box.

## 38. To Tomás · Office accounts, account-manager

For your office customers: is EVERY ticket on an office order (skip, pause, cancel, address change, swap, complaint) held for your approval in #office-orders, or only refunds and money changes? Which ones, if any, can the app just do and reply?

*Why we asked: Decides whether office tickets are actioned, blocked, or routed to Tomás.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 39. To Róisín · Customer care lead, customer-care-lead

When approval.decided comes back for a regular (non-office) customer — an approved or rejected refund, credit, skip or pause — what should the app do in each case: which reply goes to the customer, and does the ticket then get solved or closed? Who tells the customer on a rejection?

*Why we asked: The app must know its action on every approval webhook outcome.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 40. To Declan · Kitchen operations, kitchen-operations

A pause is 'until a week'. Is there a longest pause (how many weeks), what is it counted from (the request date, the next delivery), and what happens to skip or swap requests while the pause runs? What happens if the pause-until week has already passed?

*Why we asked: The app must validate the pause week and know what to do with other requests during it.*

> Never swap a meal into one that contains an allergen the subscription declares. If the only swap would, refuse the swap and tell the customer.

## 41. To Tomás · Office accounts, account-manager

If two approval requests arrive for the same office order and subject — say a duplicate ticket or the customer asking twice — should the app post one request or two, and what happens when two decisions come back for the same thing?

*Why we asked: Duplicate approvals could cause double refunds or double actions; the app needs one rule.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 42. To Tomás · Office accounts, account-manager

On office accounts: if someone other than your office contact writes in (an employee at the delivery address, or a gift recipient), what must the app do with that ticket — always route it to you, reply nothing, or ask the account holder first?

*Why we asked: The app needs the exact kinds of tickets it must never answer itself.*

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 43. To Declan · Kitchen operations, kitchen-operations

The practice copy of the systems holds records for trying the app. Can you name subscription ids in it — one declaring an allergen, one active on Tuesday, one paused or cancelled — plus a customer id with an order, so we can test swaps, skips and cutoff handling against real-shaped records?

*Why we asked: The app cannot be safely tested without real practice ids.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.

## 44. To Róisín · Customer care lead, customer-care-lead

Refusing and denying: when the app must refuse something (a swap blocked by an allergen, a skip after cutoff applying next week), should the customer reply offer an alternative or contact route, and does the ticket get solved or stay open? What status should the app set after it has fully handled a ticket?

*Why we asked: Every refusand-and-close path needs a defined reply and status.*

> Sign replies 'The Larkspur Pantry team' and keep them short and warm.

## 45. To Róisín · Customer care lead, customer-care-lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 46. To Declan · Kitchen operations, kitchen-operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> We pack three delivery days a week: Tuesday, Thursday and Saturday.

## 47. To Aoife · Accounts, accounts

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> At 09:00: Refunds and store credit both went up this month in the accounts.

## 48. To Tomás · Office accounts, account-manager

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> About twenty office customers order every week.

## 49. To Aoife · Accounts, accounts

What do you do first in this case: Customer asks for a different outcome than the standard rule (e.g. card refund for a spoiled item)? And what if that is not possible?

*Why we asked: nobody said it: Move no money, make no promise, and hand the ticket to accounts to decide.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 50. To Róisín · Customer care lead, customer-care-lead

What do you do first in this case: Customer writes again or asks how it stands after the ticket was already settled? And what if that is not possible?

*Why we asked: nobody said it: Move no money and make no new change; reply with a summary of what was already done.*

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 51. To Róisín · Customer care lead, customer-care-lead

What do you do first in this case: Someone other than the customer who paid writes in (e.g. gift recipient or office employee)? And what if that is not possible?

*Why we asked: nobody said it: Make no change, move no money, and hand the ticket to customer care (or Tomás for office- accounts).*

> We want every customer sorted the same day. Ask me about anything specific.

## 52. To Tomás · Office accounts, account-manager

When you reject an office order approval in #office-orders, should the app leave the ticket for you to reply or send a refusal to the customer?

*Why we asked: our default M11: When an approval.decided webhook arrives with an approved decision, carry out the approved action and reply to the customer. When it arrives with a rejected decision, make no change, *

> Office customers (customer ids starting office-) are mine: any refund or change on an office order needs my approval in #office-orders first.

## 53. To Aoife · Accounts, accounts

When a card refund settles via refund.settled, should the app simply mark the ticket solved or also send a follow-up reply to the customer?

*Why we asked: our default M12: When a refund.settled webhook arrives for a card refund, mark the associated ticket as solved.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 54. To Róisín · Customer care lead, customer-care-lead

When a ticket is missing an order or subscription id, or a service call fails, should the app ask the customer for details or leave the ticket open for your team?

*Why we asked: our default M13: If a required order id or subscription id is missing or does not match the customer, or if a service call fails or returns exceeds_remaining, move no money, make no change, and leave *

> At 09:00: Sunday evenings bring the most tickets, mostly about Monday deliveries and subscriptions.

## 55. To Aoife · Accounts, accounts

Can final_sale or gift_card orders be refunded or credited for missing or spoiled items?

*Why we asked: our default M14: If an order is flagged as final_sale or gift_card and the customer requests a refund or store credit, move no money and hand the ticket to accounts.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.
