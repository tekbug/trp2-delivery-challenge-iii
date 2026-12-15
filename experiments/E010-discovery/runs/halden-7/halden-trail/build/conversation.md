# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. To Rosa Mendes, head of customer operations

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At least 70% of routine tickets closed without a person, and zero policy breaches.

## 2. To Tomás Reyes, finance lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 3. To Ivy Chen, support team lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 4. To Sam Okoro, IT

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> The help desk sometimes returns 503, so retry.

## 5. To Rosa Mendes, head of customer operations

What are the outcomes we offer for a return request — refund, store credit, exchange, replacement, something else — and what decides which one the app picks?

*Why we asked: The core decision logic depends on knowing every outcome and its rules.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Rosa Mendes, head of customer operations

How many days after delivery does a customer have to ask for a return, counted from when, and what happens to a request that arrives past that limit?

*Why we asked: The app must decide eligibility by a deadline and act on late requests.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Rosa Mendes, head of customer operations

Is there a limit on how many times or how much a customer can be refunded, and is that amount rounded or capped in any way?

*Why we asked: Refund amount calculation and caps drive every refund decision.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Rosa Mendes, head of customer operations

If a customer already returned part of an order earlier and got money back, how does that affect what we do now on the rest of the order?

*Why we asked: The app needs rules for partially refunded or already-exchanged orders.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 9. To Rosa Mendes, head of customer operations

Are customers treated differently based on their history — for example, frequent returners — and if so, what is the rule, such as a number of returns in the last so many days?

*Why we asked: helpdesk_customer_returns exists, so a history-based rule likely applies.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Rosa Mendes, head of customer operations

Are there items that can never be returned or exchanged, such as certain goods, or times of year when rules change?

*Why we asked: The app must know exclusions before offering outcomes.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 11. To Tomás Reyes, finance lead

What is the approval limit in money for refunds, who approves what amount, and is the limit per refund, per order, or per line?

*Why we asked: Refunds above the limit go to team chat; exact threshold and scope matter.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 12. To Rosa Mendes, head of customer operations

When an order has multiple items and the customer asks about one, what happens to the others, and can we refund just one line?

*Why we asked: Refund actions work per line; part-order rules are needed.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 13. To Ivy Chen, support team lead

When a ticket says an item arrived damaged or faulty, what do we do differently? I mean: do we still refund it, do we ask for a photo first, and does the return window still apply?

*Why we asked: The app must pick a different path for damaged/faulty items and know whether to ask for evidence.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 14. To Ivy Chen, support team lead

What kinds of return tickets do you personally want to see, no matter what — that the app should never close on its own? For example: threats, chargebacks, legal claims, anything odd?

*Why we asked: The app needs the list of cases that must always go to a person, or it will close tickets it shouldn't.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 15. To Ivy Chen, support team lead

When a ticket has no order number or email we can match to an order, what do we do? Do we ask the customer a specific question, and how long do we wait before closing it?

*Why we asked: The app needs a rule for unmatchable requests: what to ask and what happens if the customer never answers.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 16. To Sam Okoro, IT

If the payments service is down or returns an error when we try to refund, what should the app do — retry, park the ticket, or tell someone? And what if the helpdesk itself is down?

*Why we asked: The app needs a safe fallback so it never issues a refund twice or loses a ticket when a service fails.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 17. To Tomás Reyes, finance lead

If the same customer sends the same return request twice — two tickets, or the same ticket twice — how do we avoid refunding them twice? Does the payments side catch duplicates, or must the app check?

*Why we asked: A double refund would be a policy breach; the app needs to know how duplicate requests are detected and handled.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 18. To Rosa Mendes, head of customer operations

Do you use scheduled jobs or events today — for example, an email when a return window is about to close, or a check on tickets waiting on the customer? Which ones exist and when do they run?

*Why we asked: The app may need to act on non-customer events; we need to know which ones exist and what each one should do.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 19. To Rosa Mendes, head of customer operations

When the app replies to a customer, what tone should it use and what must every message contain? For example: the policy rule the decision rests on, the refund amount, or a signature name? Is it signed as a person or as the team?

*Why we asked: Requirement 0.4 says every decision cites the policy part it rests on; we need the exact message rules.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 20. To Tomás Reyes, finance lead

For a refund above $250 that waits for approval in #refund-approvals: if nobody approves, or the customer cancels meanwhile, what happens to the ticket and to any hold on the refund? Can a partially-approved refund go through at a lower amount?

*Why we asked: The app must know what happens after an approval is refused, delayed, or arrives after the situation changed.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 21. To Ivy Chen, support team lead

You have quoted rules R1, R3, R9 and Tomás has R10 and R6. What do rules R2 and R4 say, in full? One subject: just those two rules.

*Why we asked: R2 and R4 are named parts of the policy that the app must apply and cite in its decision; we cannot build without their text.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R4: final-sale items cannot be returned unless defective. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 22. To Ivy Chen, support team lead

Nobody has yet told us R5, R7 and R8. Are they rules you know, and if so what does each one say? If one belongs to someone else, whose is it?

*Why we asked: These look like the policy parts on special customers, goods or exceptions; the app cannot decide routine tickets correctly without them.*

> R7: an item returned without parts it was sold with gets a 15% deduction on that item. R8: a gift recipient gets store credit only.

## 23. To Tomás Reyes, finance lead

The approval rule R10 says a refund above $250 waits in #refund-approvals. If no one approves within some time, what happens to the ticket and the customer — does anyone follow up, and after how long? Is there a partial-approval at a lower amount?

*Why we asked: The app must decide what state the ticket sits in while approval is pending and what to do if the decision never comes.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 24. To Ivy Chen, support team lead

Rule R9 says with no order number or matching email we ask the customer and take no other action. How long do we wait for their reply before closing the ticket, and what status does it sit in meanwhile?

*Why we asked: The app needs the waiting window and the closing action for unmatched tickets, or it will hold them forever.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 25. To Ivy Chen, support team lead

An order can be a gift, so the payer is not the customer. For a refund on a gift order, who gets the money — the buyer or the gift recipient — and is a store credit for a gift given to the buyer instead?

*Why we asked: payments_refund and payments_credit target a customer; the app must know which person each outcome goes to for gift-flagged orders.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R8: a gift recipient gets store credit only.

## 26. To Ivy Chen, support team lead

For a return where the customer wants an exchange instead of a refund: who chooses the outcome — the customer's request, or the policy? And after an exchange or replacement is sent, can the customer still ask for a refund on that line, and under which rule?

*Why we asked: The app must pick among refund, credit, exchange and replacement; we need what decides the pick and what happens after each.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 27. To Sam Okoro, IT

You said to put an idempotency key on every money call. What should the key be made of — for example ticket ID plus line ID — and when the payments service keeps failing after retries, does the app park the ticket with a person or post to a channel?

*Why we asked: Refund safety depends on the key construction and the failure path when payments is down.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 28. To Ivy Chen, support team lead

What must every customer-facing reply contain — the policy rule reference, the refund amount, a return label? Is it signed as a named person, the support team, or something else, and does the customer see the rule number or plain wording?

*Why we asked: The app writes replies itself; we need the required content and signature to build the message template.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 29. To Ivy Chen, support team lead

Rules R1 through R4, R6 through R11 have all been described, but nobody has told us what R5 says. Please give R5 in full: what it covers and what the app should do under it.

*Why we asked: The app must cite the policy rule behind every decision; R5 is missing and may change outcomes in cases we cannot yet predict.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R4: final-sale items cannot be returned unless defective.

## 30. To Ivy Chen, support team lead

Under R2 (day 31–60), the customer can get store credit or an exchange. Who picks between those two — the customer's request, or a fixed order of preference? And within R1's window (day 0–30), can the customer choose credit or exchange instead of a refund if they ask for it?

*Why we asked: The app must decide which outcome to execute when more than one is allowed; we cannot guess the tie-break.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 31. To Tomás Reyes, finance lead

When we refund an item, is the shipping fee on the order refunded too — always, only when the whole order is returned, or only for defective items? If part of the order is returned, how much of the shipping fee comes back?

*Why we asked: payments_refund can include the shipping fee; the app needs the exact rule to avoid over- or under-refunding.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 32. To Tomás Reyes, finance lead

Store credit given under R2, R8 or otherwise: is the amount always exactly what was paid for the line, and can credit be refused or reduced like a refund can?

*Why we asked: payments_credit does not check the amount against what was paid, so the app must compute the credit itself with a defined rule.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 33. To Ivy Chen, support team lead

R7 says an item returned missing parts gets a 15% deduction. Is 15% of the item's price, or of the whole order? Does the deduction apply to store credit and exchanges too, or only refunds? Is there any part whose absence is excused — for example packaging?

*Why we asked: The app must compute the exact deduction and know whether it applies to every outcome, not just refunds.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 34. To Ivy Chen, support team lead

R11 hands a ticket to a person when the same customer has more than 3 returns in the last 90 days. Does the current return request count toward the 4, or only completed ones before it? Does an exchange or replacement count as a 'return' in that count?

*Why we asked: helpdesk_customer_returns gives a count; the app must know whether to add 1 and what counts as a return.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 35. To Tomás Reyes, finance lead

When a refund above $250 is waiting for approval, what status does the ticket sit in and what does the customer see meanwhile? If approval is denied, does the app tell the customer, and is the whole refund refused or can a person approve a lower amount?

*Why we asked: The app must park the ticket and answer the customer while approval is pending, and act on a denial; nobody has described this yet.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 36. To Ivy Chen, support team lead

For damaged or defective items under R3, do we ask the customer for a photo or other evidence before offering a replacement or refund, or do we take their word? If we ask and they never send it, what happens to the ticket?

*Why we asked: The app must know whether evidence is required before acting, and what to do when the customer doesn't provide it.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 37. To Ivy Chen, support team lead

R9 says with no order number or matching email we ask the customer and take no other action. How many days do we wait for their reply before closing the ticket, and what status does the ticket sit in while waiting? Is there a follow-up nudge before closing?

*Why we asked: The app sets waiting_on_customer status and must know when to auto-close and whether to remind.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 38. To Sam Okoro, IT

When the payments service keeps failing after retries, should the app set the ticket to a person (with_person) or post to a channel — and which channel? Same question for when the helpdesk itself is down: where does the app park work so nobody loses it?

*Why we asked: The app must have a defined fallback path for each failing service so money and tickets are never lost.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 39. To Sam Okoro, IT

Approval decisions arrive as approval.decided deliveries and can arrive twice. Besides approvals, what other scheduled jobs or events should the app expect — for example a nudge on tickets waiting on the customer, or a warning before a return window closes? For each: when does it fire and what should the app do?

*Why we asked: The app runs on live events; any event we don't know about will be handled wrong or not at all.*

> Test mode only. Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 40. To Tomás Reyes, finance lead

R6 says a refund or credit never exceeds what was paid for the returned items, less anything already refunded. If the same return request arrives twice — two tickets, or the same ticket replayed — does the payments service itself block the second refund, or must the app detect the duplicate before calling payments_refund? How should it tell a real second return apart from a duplicate?

*Why we asked: A double refund breaks the zero-breach goal; we must know whether dedup is our job or the service's.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 41. To Rosa Mendes, head of customer operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 42. To Tomás Reyes, finance lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 43. To Ivy Chen, support team lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 44. To Sam Okoro, IT

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 45. To Ivy Chen, support team lead

Your rules are numbered. Is there a rule R12, and what does it say?

*Why we asked: a number nobody has explained*

> R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 46. To Ivy Chen, support team lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 47. To Tomás Reyes, finance lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 48. To Rosa Mendes, head of customer operations

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 49. To Tomás Reyes, finance lead

When an approval in #refund-approvals is denied, should the app hand the ticket to a person or reply directly to the customer?

*Why we asked: our default M14: If an approval request in #refund-approvals is denied, do not issue any refund or credit; add an internal note recording the decision and hand the ticket to a person (with_person).*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 50. To Sam Okoro, IT

When the payments service keeps failing after retries, should the app set the ticket to with_person, post to a channel, or both?

*Why we asked: our default M20: If the payments service continues to fail after retries, do not promise a refund to the customer; add an internal note and set the ticket to with_person.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.
