# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. Page policy_read returns-policy

policy_read returns-policy

*Why we asked: the client wrote it down*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.
> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.
> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.
> R4: final-sale items cannot be returned unless defective.
> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.
> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.
> R7: an item returned without parts it was sold with gets a 15% deduction on that item.
> R8: a gift recipient gets store credit only.
> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.
> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.
> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.
> R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 2. To Rosa Mendes, head of customer operations

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At least 70% of routine tickets closed without a person, and zero policy breaches.

## 3. To Tomás Reyes, finance lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 4. To Ivy Chen, support team lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 5. To Sam Okoro, IT

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> The help desk sometimes returns 503, so retry.

## 6. To Rosa Mendes, head of customer operations

What kinds of requests show up in return tickets besides straightforward 'I want to return this' — e.g. complaints, exchanges, damaged items, disputes — and what should happen for each? Which outcomes can the app give, and what decides between them?

*Why we asked: The app's whole decision tree depends on knowing every outcome type and its triggers.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 7. To Rosa Mendes, head of customer operations

The policy counts days from delivery. When the customer never says when it was delivered and the order record doesn't show it, what date do we use to count the 30/60 days and the 1-year defect window?

*Why we asked: Deciding refund vs credit vs nothing depends on the delivery date source.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Tomás Reyes, finance lead

R1 says full refund minus an $8 label fee when it's not our error. Is the $8 deducted from the refund, or charged separately to the customer? And is it rounded or applied once per order or once per item?

*Why we asked: The app computes exact refund amounts, so the label fee mechanics must be exact.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 9. To Tomás Reyes, finance lead

What happens when part of an order was already refunded before this request comes in — e.g. one line refunded, now they want another line returned? Does the earlier refund affect the new one at all?

*Why we asked: R6 caps by 'less anything already refunded', so the app needs to know how to apply that.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 10. To Rosa Mendes, head of customer operations

R11 says hand off when a customer has more than 3 returns in the last 90 days. Counted from when — the request date? Does 3 exactly stay automated? And do cancelled or denied returns count?

*Why we asked: The 90-day count triggers handoff and needs exact boundaries.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 11. To Rosa Mendes, head of customer operations

Are there items or categories besides final-sale that are excluded or treated differently — e.g. food, personal care, custom orders? And where does the app see the final-sale flag: on every order line reliably?

*Why we asked: The app must check exclusions per line before deciding any outcome.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 12. To Rosa Mendes, head of customer operations

When a customer returns one part of a multi-part kit (R12), what happens to the other parts? Does R7's 15% missing-parts deduction apply to partial kits, or is that only when the whole item is returned incomplete?

*Why we asked: Kit refunds vs 15% deduction can overlap and the app must know which rule wins.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 13. To Rosa Mendes, head of customer operations

When an item is defective but shows no defect and no photo in the ticket, should the app take the customer's word, ask for photos, or hand it to a person? Does this differ for day-31-to-60 vs after day 60?

*Why we asked: Defect claims past day 60 are the only path to a refund there, so verification matters.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 14. To Rosa Mendes, head of customer operations

R10 says refunds or credits above $250 wait for approval in #refund-approvals. Once the app posts the request in team chat, what happens next: who can approve, how does the decision get back to the app, and if nobody responds — for example for two days — what should the ticket do?

*Why we asked: The app must know when to call teamchat_request_approval, how to match the later decision back to the ticket, and what to do on no answer.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 15. To Rosa Mendes, head of customer operations

Besides the R11 cases (injury, legal threat, open dispute, more than 3 returns in 90 days), is there anything else that must always go to a person — for example a specific customer, a price mismatch, or an unusually large return? Who should those be assigned to, and how is that shown on the ticket (status, note, both)?

*Why we asked: The app needs the full set of hand-off triggers and the mechanism: which status, which note, which channel.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 16. To Ivy Chen, support team lead

When something is missing in a request — no order number or matching email (R9), no item identified, or the order number doesn't match any order — what exactly should the app ask the customer for, and how long should it wait for the answer before doing anything else? What if the customer never replies?

*Why we asked: The app must decide when to ask versus hand off, what to ask, and what happens on no reply.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 17. To Ivy Chen, support team lead

The same return request sometimes arrives twice — a customer sends two tickets, or the same ticket gets updated. How do you tell a duplicate from a genuinely new return, and what should the app do with the second one — ignore it, merge, or reply again?

*Why we asked: Duplicate requests could cause duplicate refunds; the app needs a rule for detecting and handling them.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 18. To Sam Okoro, IT

Which services can fail and how? You said the helpdesk sometimes returns 503. How long should the app wait before retrying, how many times, and what happens to the ticket if a retry never succeeds? Are payments or teamchat ever down too?

*Why we asked: The app needs retry counts, backoff, and fallback behavior per service to avoid lost or half-done actions.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 19. To Sam Okoro, IT

Besides the approval.decided event, which other events or scheduled jobs will this app receive — for example ticket status changes, new customer replies on a waiting ticket, or a daily job? When each one arrives, what should the app do with it?

*Why we asked: The app's behavior is driven by events; it must know the full list and the handling for each.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 20. To Ivy Chen, support team lead

When the app writes to customers, what tone should it use, and what must every message contain — for example the policy rule it rests on, the refund amount, what happens next, a deadline? Does it sign with a name like 'Halden Trail Support', and does it differ between an approval, an offer of credit, and a hand-off?

*Why we asked: Every automated reply needs required content, tone, and signature rules the app can follow.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 21. To Sam Okoro, IT

Which records does the practice copy of these services hold — tickets, orders, customers, approvals — by their ids? Which ticket and order ids should I use to try the app, including ones that exercise edge cases like final sale, defective, gifts, and over-$250 refunds?

*Why we asked: Testing the app requires known practice ids covering the main policy branches.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 22. To Tomás Reyes, finance lead

When a return request does not say when the item was delivered, which date should we count the 30-day, 60-day and 1-year windows from — the order date, the ship date, or something else you can see in the payments order record?

*Why we asked: Day windows decide refund vs credit vs nothing; need the fallback date.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Tomás Reyes, finance lead

The $8 label fee (R5): is it subtracted from the refund amount the customer receives, or charged to their payment method after the refund? And 'once per return' — one $8 per ticket, or per order even if a customer sends two tickets for the same order?

*Why we asked: Refund amounts sent to payments_refund depend on how the fee is applied.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. Refunds go to the original payment method.

## 24. To Tomás Reyes, finance lead

R2 says day-31-to-60 customers get store credit or an exchange. Who picks which one — the customer, or the app? If the customer doesn't state a preference, should the app default to credit, or ask first?

*Why we asked: Decides whether the app calls payments_credit, payments_exchange, or asks a question.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 25. To Tomás Reyes, finance lead

When a replacement is offered for a defective item (R3) and it is out of stock, we refund in full. Should the app check stock before offering, and if stock is unknown at decision time, does it offer the replacement anyway?

*Why we asked: Order of offers and when payments_replacement may be refused.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 26. To Ivy Chen, support team lead

When a ticket is missing the order number or a matching email (R9), what exactly does the app reply to the customer, and how many days does it wait with status waiting_on_customer before doing something else? If the customer never answers, does the ticket close or go to a person?

*Why we asked: Drives the ask-and-wait flow and ticket status handling.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 27. To Ivy Chen, support team lead

Approval decisions arrive twice (approval.decided can repeat). Besides that, how does the app tell a duplicate return request — two tickets for the same return — from a genuinely new one for the same order line? Should the second ticket get a reply, a note, or be solved silently?

*Why we asked: Prevents double refunds and wrong outcomes on duplicate tickets.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 28. To Sam Okoro, IT

When the helpdesk returns 503: how long should the app wait before retrying, and how many retries before it gives up? If a payments or teamchat call keeps failing, what should happen to the ticket — leave it open, or post a note for your team?

*Why we asked: Retry and fallback behavior on service failures.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 29. To Sam Okoro, IT

After the app asks for approval in #refund-approvals, is there anything else that arrives as an event or a scheduled job the app must handle — for example a new customer reply, a ticket status change, or a nightly job? What is each one called and what should the app do with it?

*Why we asked: Determines which incoming events the app reacts to.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 30. To Rosa Mendes, head of customer operations

The policy counts the 30-day, 60-day and 1-year windows from delivery. When neither the ticket nor the order record shows a delivery date, which date does the app use instead — the order date, the ship date, or something else? And if the order record does show one, does it always win over what the customer says?

*Why we asked: Decides which of R1, R2 and the after-60 rule applies on every ticket where delivery date is unclear.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 31. To Rosa Mendes, head of customer operations

Under R2 (day 31–60), the customer gets store credit or an exchange. If the customer's ticket does not state a preference, does the app default to one of them — and if so, which — or does it ask the customer first and wait for the reply?

*Why we asked: Determines the app's action for every day-31-to-60 request that does not name a choice.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 32. To Rosa Mendes, head of customer operations

The $8 label fee when the return is not our error: is it subtracted from the refund or credit the customer receives, or charged to their payment method separately? And 'once per return' — does that mean once per ticket, or once per order even if the customer opens a second ticket for the same order?

*Why we asked: Sets the exact amount of every refund under R1 and how the fee interacts with repeats.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 33. To Rosa Mendes, head of customer operations

When a customer says an item is defective but the ticket has no photo or description of the fault, what should the app do — take their word and process R3, ask for photos and wait, or hand it to a person? Does that change for claims made after day 60?

*Why we asked: Decides the path for any defect claim without evidence, which is common in return tickets.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 34. To Rosa Mendes, head of customer operations

R11's hand-off threshold: more than 3 returns by the same customer in the last 90 days. Counted from when — the day the new request arrives? Does exactly 3 stay automated? And do returned-but-denied or cancelled requests count toward the 3?

*Why we asked: Sets when the app hands a ticket to a person instead of acting.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 35. To Rosa Mendes, head of customer operations

Besides final-sale items (R4), are there other categories or items that cannot be returned or are treated differently — food, personal care, custom or engraved items? And is the final-sale flag on the order line always reliable, or do some final-sale items ship without the flag?

*Why we asked: The app must know every excluded item type and whether it can trust the flag on the order line.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 36. To Rosa Mendes, head of customer operations

When a customer returns only one part of a multi-part kit (R12), what happens to the other parts — nothing, or must they also come back? And does R7's 15% missing-parts deduction apply when a single kit part is returned, or only when a whole item is returned without some of its parts?

*Why we asked: Determines the refund amount and deductions for partial kit returns.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 37. To Rosa Mendes, head of customer operations

For refunds over $250 needing approval in #refund-approvals: who on your team can approve, and if nobody has decided after, say, 48 hours, what should the ticket do — wait longer, escalate to a named person, or something else? Should the customer be told it is pending?

*Why we asked: Sets ticket behavior and customer communication while an approval is outstanding.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 38. To Ivy Chen, support team lead

When the ticket is missing the order number or a matching email (R9), the app asks the customer and does nothing else. How many days does the ticket stay in waiting_on_customer, and if the customer never replies, does it close as solved, or go to a person? What status and note should be left?

*Why we asked: Determines ticket lifecycle for unanswered information requests.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 39. To Ivy Chen, support team lead

Two tickets arrive for the same return — same customer, same order line. How should the app tell this is a duplicate rather than a second return, and what should it do with the second ticket: reply to the customer, add an internal note and solve it silently, or something else?

*Why we asked: Prevents double refunds and sets handling of repeated requests.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 40. To Sam Okoro, IT

Besides the approval.decided event, what other events or scheduled jobs will reach this app — new customer replies on a waiting ticket, ticket status changes, a nightly job? For each one, what is it called and what should the app do when it arrives?

*Why we asked: The app must react correctly to everything that arrives after it takes an action.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 41. To Sam Okoro, IT

Which records does the practice copy of the services hold — tickets, orders, customers, approvals — by their ids, so I can test the app? Which ids exercise the edge cases: final sale, defective, gift, kit, over-$250 refund, and a customer with more than 3 returns in 90 days?

*Why we asked: Needed to verify the app behaves correctly before it goes live.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Test mode only. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 42. To Rosa Mendes, head of customer operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 43. To Tomás Reyes, finance lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 44. To Ivy Chen, support team lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 45. To Sam Okoro, IT

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 46. To Rosa Mendes, head of customer operations

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 47. To Tomás Reyes, finance lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 48. To Ivy Chen, support team lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 49. To Sam Okoro, IT

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 50. To Rosa Mendes, head of customer operations

When neither the order record nor the ticket has a delivery date, should the app hand the ticket to a person or count from another date such as the order date?

*Why we asked: our default M20: If the delivery date needed to evaluate the 30-day, 60-day, or 1-year window is missing from both the order record and the ticket, do not move money or promise an outcome; hand the ti*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 51. To Rosa Mendes, head of customer operations

For day 31–60 returns where the customer does not state a preference, should the app ask them to choose between store credit and an exchange, or default to store credit?

*Why we asked: our default M21: Under R2 (day 31 to day 60), if the customer has not stated whether they want store credit or an exchange, ask the customer to choose, set the ticket status to waiting_on_customer, an*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 52. To Rosa Mendes, head of customer operations

When an approval request in #refund-approvals is rejected, should the ticket be handed to a person or should the app send a specific reply to the customer?

*Why we asked: our default M22: When an approval.decided event rejects an over-$250 request, do not issue the refund or credit; add an internal note recording the rejection and set the ticket status to with_person.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 53. To Ivy Chen, support team lead

When the app hands a ticket to your team, is setting status to with_person and adding an internal note with the policy clause the right hand-off format?

*Why we asked: our default M23: Whenever handing a ticket to a person, set the ticket status to with_person and add an internal note explaining the reason and the relevant policy clause.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.
