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

What kinds of return or refund requests count as "routine" that the app should handle on its own, and what kinds show up that don't fit any policy rule — for example exchanges when the customer wants a different size, or requests with no return at all, like order cancellations before delivery?

*Why we asked: Decides which tickets the app resolves itself versus routes to a person, and what outcomes the app must produce beyond refund/credit/exchange.*

> At least 70% of routine tickets closed without a person, and zero policy breaches. R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 7. To Rosa Mendes, head of customer operations

For the 30-day and 60-day return windows, and the 1-year defect window: what happens if the delivery date is missing or unknown in the order record — do we fall back to the order date, ask the customer, or something else?

*Why we asked: The app must compute day counts to pick refund vs credit vs nothing; missing delivery date changes the branch.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Tomás Reyes, finance lead

The $8 label fee is "deducted once per return" — deducted from what exactly, and how? If a customer returns two items in one request, is it $8 total? Is the fee taken out before or after the 15% missing-parts deduction, and is the refund rounded, and to what?

*Why we asked: Refund math must be exact to avoid policy breaches; the order and rounding of deductions changes the amount sent to payments_refund.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 9. To Tomás Reyes, finance lead

R6 caps a refund at what was paid less anything already refunded. If part of a line was already refunded or credited, and the customer asks for the rest, does the app just refund the remainder, or should something else happen — and does a previously issued exchange or replacement reduce the cap too?

*Why we asked: Payments return refunded/credited/remaining flags; the app needs the rule for computing the remaining allowed amount.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 10. To Rosa Mendes, head of customer operations

A gift recipient gets store credit only (R8). If a gift order's recipient asks for a refund and the buyer also contacts us, who do we deal with, and what does the app tell the other party? Are there other customer types treated differently, like wholesale or staff accounts?

*Why we asked: The gift flag on the order drives outcome; the app must know who it may speak to and what exceptions exist.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 11. To Rosa Mendes, head of customer operations

Which items or situations are treated specially beyond final-sale and kit parts? For example: items marked as hazardous or oversized that can't get a shipping label, or items that must go back to the manufacturer rather than us — what should the app do with those?

*Why we asked: The app needs to know which items it can auto-process end-to-end and which it must route to a person.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 12. To Ivy Chen, support team lead

R12 gives the formula for refunding one kit part. What if the customer returns some parts of a kit — does each part get that calculation, does the $8 fee or the 15% missing-parts deduction apply per part, and if the whole kit comes back is it refunded as the kit price instead?

*Why we asked: Kit math decides the refund amount; the app must handle partial versus whole-kit returns without guessing.*

> R7: an item returned without parts it was sold with gets a 15% deduction on that item. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 13. To Ivy Chen, support team lead

R3 covers items defective in normal use for 1 year. When a customer says an item is defective, how does the app decide the claim is real enough to act on — is there a threshold, photos required, or a pattern (same SKU failing) — before it offers a replacement or refund?

*Why we asked: Defect claims unlock refund even past day 60; the app needs the rule for when to believe and process a defect claim automatically.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 14. To Tomás Reyes, finance lead

Refunds or credits above $250 wait for approval in #refund-approvals (R10). After the app asks for approval, how does the decision come back to it, how long should it wait, and what happens to the ticket and the customer reply while it waits — and if approval is denied, what does the app do then?

*Why we asked: The app must know how to send, wait for, and act on approval decisions before refunding.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 15. To Rosa Mendes, head of customer operations

Beyond the R11 cases (injury, legal threat, open dispute, more than 3 returns in 90 days), is there anything else that must always go to a person no matter what the policy says — for example angry customers, media attention, or requests from a specific person?

*Why we asked: Decides which tickets the app must never close on its own.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 16. To Ivy Chen, support team lead

When something is missing or does not match — no order number and no matching email, a claimed item not on the order, or a delivery date that isn't in the order record — what does the app do in each case: ask the customer, hand it to a person, or something else?

*Why we asked: The app needs a rule for each kind of missing or mismatched data.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 17. To Sam Okoro, IT

What should the app do when the same return request arrives twice — two tickets about the same order line, or the same ticket updated twice? Should it check for an existing refund before acting again, and how does it tell the tickets apart?

*Why we asked: Duplicate requests could cause duplicate refunds.*

> Put an idempotency key on every money call. Approval decisions can arrive twice.

## 18. To Sam Okoro, IT

You said the help desk sometimes returns 503, so retry. For each service — payments refund, credit, exchange, label, teamchat, helpdesk — what failures can happen, how many times should the app retry, how long to wait, and what should it do if a retry still fails (for example after a refund already went through)?

*Why we asked: The app must handle partial failures without double-refunding.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 19. To Sam Okoro, IT

Besides customer messages, what events will the app receive — for example approval.decided from team chat, helpdesk ticket updates, or payment events — and does anything run on a schedule, like chasing customers who never sent the item back?

*Why we asked: The app must handle events that are not customer requests.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 20. To Ivy Chen, support team lead

When the app writes to a customer on a ticket, what tone should it use, what must every message contain (policy section it rests on, amounts, next steps?), how should it be signed, and when should it add an internal note instead of a customer reply?

*Why we asked: 0.4 requires every decision to cite the policy, and customer-facing wording matters.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 21. To Sam Okoro, IT

What records does the practice copy of the services hold — orders, tickets, customers, returns — by their ids, so the app can be tried on them before going live? Which ids should we test with?

*Why we asked: The app must be validated against practice data before acting on live tickets.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Test mode only.

## 22. To Tomás Reyes, finance lead

You said the $8 label fee is deducted once per return. From what amount is it deducted, and in what order relative to the 15% missing-parts deduction and the kit-part calculation? If two items come back in one request, is it $8 total? And is the final refund rounded, and to what?

*Why we asked: The app computes the refund amount; order of deductions and rounding change every refund it issues.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 23. To Tomás Reyes, finance lead

R6 caps a refund at what was paid less anything already refunded. If part of a line was already refunded or credited, does the app refund the remaining amount automatically? Does a prior exchange or replacement lower the cap? If the cap is zero or negative, what happens to the request?

*Why we asked: Determines what the app does on repeat or partial-refund orders.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 24. To Tomás Reyes, finance lead

For approval requests over $250: how long should the app wait for a decision, and what happens to the ticket and the customer while it waits? If the decision is denied, what should the app tell the customer and do with the ticket?

*Why we asked: Controls waiting behavior, ticket status, and the reply on denial.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 25. To Tomás Reyes, finance lead

When the delivery date is missing from an order record, do we count the 30/60-day and 1-year windows from the order date instead, or ask the customer, or something else? Who can see the delivery date?

*Why we asked: Every window decision depends on what date the app counts from.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 26. To Tomás Reyes, finance lead

A gift recipient gets store credit only (R8). If the buyer also contacts us about the same gift order, who do we act for, and what does the app tell the other party? Are there other customer types treated differently, like staff or wholesale accounts?

*Why we asked: Decides which party the app refunds and how it replies.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 27. To Tomás Reyes, finance lead

Are there items or situations beyond final-sale and kit parts that are treated differently — hazardous or oversized items that cannot get a return label, or items that must go back to the manufacturer? What should the app do with those?

*Why we asked: Changes outcome and label handling for these items.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 28. To Tomás Reyes, finance lead

When a customer wants an exchange for a different size or a different item entirely, rather than a defect replacement — what does the app do: use payments_exchange, offer credit, or hand it to a person? What if the wanted item costs more or less than the original?

*Why we asked: Exchanges for different items are a common request the policy does not cover.*

> Refunds go to the original payment method.

## 29. To Tomás Reyes, finance lead

When a customer says an item is defective under R3, is anything needed before the app offers a replacement — photos, a description, a number of prior claims? What makes a defect claim too weak to act on, and what does the app do then?

*Why we asked: Decides whether the app acts or asks/hands over on defect claims.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 30. To Ivy Chen, support team lead

The $8 label fee is deducted once per return — deducted from what, and in what order relative to the 15% missing-parts deduction? If two items come back in one request, is it $8 total? Is the refund rounded, and to what?

*Why we asked: The app must compute the refund amount exactly; order of deductions changes the cents it refunds.*

> R7: an item returned without parts it was sold with gets a 15% deduction on that item. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 31. To Ivy Chen, support team lead

When a refund or credit above $250 waits for approval in #refund-approvals: how long should the app wait, what happens to the ticket and the customer reply while it waits, and if the decision is denied, what does the app tell the customer and do with the ticket?

*Why we asked: The app needs the waiting behaviour, ticket status, and denial handling to act on approval.decided events.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 32. To Ivy Chen, support team lead

A gift recipient gets store credit only (R8). If the buyer also contacts us about the same gift order, who do we act for, and what does the app tell the other party? Are there other customer types treated differently, like staff or wholesale accounts?

*Why we asked: Decides whose request the app honours and who gets credit versus refund.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R4: final-sale items cannot be returned unless defective. R8: a gift recipient gets store credit only.

## 33. To Ivy Chen, support team lead

R6 caps a refund at what was paid less anything already refunded. If part of a line was already refunded or credited, does the app refund the remainder automatically? Does a prior exchange or replacement lower the cap? If the cap is zero or negative, what happens?

*Why we asked: The app sees refunded/credited/remaining fields and must know what to do with them.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 34. To Ivy Chen, support team lead

When a customer wants an exchange for a different size or a different item (not a defect replacement), what does the app do — use payments_exchange, offer credit, or hand it to a person? What if the wanted item costs more or less than the original?

*Why we asked: Size and item swaps are common requests; the app needs a rule for which outcome to pick.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 35. To Ivy Chen, support team lead

R12 refunds a kit part at kit price × part list price ÷ sum of the kit's list prices. If several kit parts come back, does each part get that calculation, does the $8 fee or 15% deduction apply per part, and if the whole kit comes back is it refunded at the kit price instead?

*Why we asked: Decides the refund math for multi-part and whole-kit returns.*

> R7: an item returned without parts it was sold with gets a 15% deduction on that item. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 36. To Ivy Chen, support team lead

When a customer claims an item is defective under R3, is anything needed before the app offers a replacement — photos, a description, a number of prior claims? What makes a defect claim too weak to act on, and what does the app do then?

*Why we asked: The app must decide when to trust a defect claim without a person.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 37. To Ivy Chen, support team lead

When the delivery date is missing from the order record, do we count the 30/60-day and 1-year windows from the order date instead, ask the customer, or something else?

*Why we asked: Missing delivery dates decide which return window applies.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 38. To Rosa Mendes, head of customer operations

A customer asks to exchange an unused item for a different size or a different item, not a defect case. Should the app use the exchange (payments_exchange) on its own, and when the wanted item costs more or less than the original, should it charge or refund the difference? If some part of this must go to a person, where is the line?

*Why we asked: Decides whether the app can complete size/item exchanges end-to-end and how it prices the difference.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 39. To Rosa Mendes, head of customer operations

When a refund or credit above $250 waits for approval in #refund-approvals: how long should the app wait, what status does the ticket take and does the customer get a reply while it waits, and if the decision is denied, what does the app tell the customer and do with the ticket?

*Why we asked: The app must hold tickets, message customers, and act on denials without guessing.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 40. To Rosa Mendes, head of customer operations

The $8 label fee is deducted once per return. Deducted from what, and in what order relative to the 15% missing-parts deduction? If two items come back in one request, is it $8 total? Is the final refund rounded, and to what?

*Why we asked: Fixes the exact arithmetic of every non-our-error refund the app issues.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 41. To Sam Okoro, IT

If an approval request in #refund-approvals never gets a decision (nobody answers), should the app wait forever, escalate somewhere after some time, or close the request? Is there anything scheduled or an event when an approval is stale?

*Why we asked: The app must know what to do when approval.decided never arrives, and what scheduled jobs it owns.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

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

## 50. To Tomás Reyes, finance lead

When an approval over $250 is pending or denied, should the ticket stay open while waiting and be handed to a person if denied?

*Why we asked: our default M20: While an approval request over $250 is pending in #refund-approvals, move no money, inform the customer that the request is under review without promising approval, and keep the ticke*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 51. To Tomás Reyes, finance lead

Should the 15% missing-parts deduction apply to each item before the $8 per-return label fee is subtracted, and should amounts be rounded to the nearest cent?

*Why we asked: our default M21: Apply the 15% missing-parts deduction (R7) to each affected item before subtracting the single $8 return label fee (R5) once per return, and round final currency amounts to the neares*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 52. To Rosa Mendes, head of customer operations

Should tickets with a missing delivery date, a claimed item not on the order, or an exchange with a price difference be handed to a person?

*Why we asked: our default M22: If the delivery date is missing from the order record, if a claimed item is not on the order, or if a request falls outside the written policy rules (such as an exchange with a price *

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.
