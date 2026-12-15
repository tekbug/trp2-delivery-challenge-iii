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

What are the different kinds of return and refund requests your team sees, and what does each kind lead to (refund, credit, exchange, replacement, label, rejection)?

*Why we asked: Decides the full set of outcomes the app must route between.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 6. To Rosa Mendes, head of customer operations

For a return to be accepted, what is the time limit — how many days from what date (delivery date, order date), and what happens when a request comes in past that limit?

*Why we asked: Determines whether requests are auto-approved or rejected.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Tomás Reyes, finance lead

What is the approval limit for refunds above which a person must approve in team chat first, and does it count per refund, per line, or per customer?

*Why we asked: Sets when the app must call teamchat_request_approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 8. To Tomás Reyes, finance lead

When a refund is given, is the shipping fee refunded too, always or only in some cases? What is returned when part of an order was already refunded earlier?

*Why we asked: Determines refund amounts and whether partial history is checked.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 9. To Rosa Mendes, head of customer operations

What kinds of items or situations are treated differently or excluded from the returns policy (final sale, used items, certain categories)?

*Why we asked: Defines exclusions the app must catch.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Rosa Mendes, head of customer operations

When an item arrives damaged, faulty, or not as promised, how does that change what is offered — full refund including shipping, free replacement, no return needed?

*Why we asked: A distinct set of outcomes for faulty goods.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 11. To Ivy Chen, support team lead

What kinds of tickets do you always want routed to a person no matter what the policy says?

*Why we asked: Defines the pass-through cases.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 12. To Rosa Mendes, head of customer operations

When a request is missing information (which item, why, order number), what do you do — ask the customer and wait, or close it? And how long do you wait for a reply before following up?

*Why we asked: Drives waiting_on_customer flows and follow-up timing.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 13. To Rosa Mendes, head of customer operations

Your team numbered rules R1 to R11. We have R5, R6, R10, R11. What do R1, R2, R3 and R4 say — the time limit for returns and what happens past it, and any other rules of the returns policy?

*Why we asked: The core policy rules that decide outcomes are missing; the app cannot decide any return without them.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 14. To Rosa Mendes, head of customer operations

What do R7, R8 and R9 say? We know R5 (our-error refunds shipping), R6 (never refund more than paid less already refunded), R10 ($250 approval), and R11 (when to hand to a person) — but not R7, R8 and R9.

*Why we asked: Same: unknown policy rules leave gaps the app would have to guess in live decisions.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 15. To Tomás Reyes, finance lead

When part of an order was already refunded or exchanged before, how does the app calculate the refund for a new request on the same items — and can a customer get a refund plus an exchange on the same line?

*Why we asked: R6 caps refunds at paid-minus-already-refunded, but the app must know what counts as already refunded and whether credit/exchange also reduce the cap.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 16. To Rosa Mendes, head of customer operations

What kinds of customers are treated differently — first-time buyers, VIP accounts, customers whose order was a gift, or customers who ask by email that differs from the order email?

*Why we asked: Gift orders and matching customer to order affect who gets the refund and which rules apply.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 17. To Rosa Mendes, head of customer operations

When a customer returns one line of a multi-line order, is anything refunded or charged for the other lines that stay — and does the $8 label fee apply once per return or per line?

*Why we asked: Decides refund amounts and fees on the most common request type: partial returns.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 18. To Ivy Chen, support team lead

When the same return request arrives twice — customer sends two tickets, or the same ticket is processed again — what should the app do so we never refund twice?

*Why we asked: Double refunds would be the worst kind of policy breach for this app.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 19. To Sam Okoro, IT

When the helpdesk or payments service fails or times out, what should the app do — how many times to retry, and when should it stop and hand the ticket to a person instead?

*Why we asked: A refund that half-completes needs a defined fallback; retry behaviour was only hinted at with 503.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 20. To Rosa Mendes, head of customer operations

When the app replies to a customer, what tone should it use, what must every reply contain (policy citation, next steps, refund amount), and how is it signed — as Halden Trail, a team name, or a person's name?

*Why we asked: Every automated reply depends on this; the app must decide tone and required content on its own.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 21. To Rosa Mendes, head of customer operations

Your team numbered rules R1 to R11. We know R5, R6, R10 and R11. What does R1 say exactly — the whole rule, including any amounts, days, or dates it mentions?

*Why we asked: R1–R4 likely hold the time limit and eligibility rules that decide most routine outcomes; the app cannot route a request without them.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 22. To Rosa Mendes, head of customer operations

What does rule R2 say exactly? Please give the whole rule, including what triggers it and what outcome it leads to.

*Why we asked: Unknown rule R2 could change which outcome applies to a request; every decision must cite it.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Rosa Mendes, head of customer operations

What does rule R3 say exactly? Please give the whole rule, including any limits, counted-from dates, and what happens beyond them.

*Why we asked: The time limit for returns is still unknown and is the single most-used rule for 400 requests a week.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 24. To Rosa Mendes, head of customer operations

What does rule R4 say exactly? Please give the whole rule, including what it leaves open and what happens in those cases.

*Why we asked: R4 may say what happens past the return limit; the app must know that outcome, not guess.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 25. To Rosa Mendes, head of customer operations

What does rule R7 say exactly? Please give the whole rule, including any items, categories, or situations it names and what outcome it requires.

*Why we asked: R7–R9 probably cover excluded or specially treated goods; without them the app may refund items that must never be refunded.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 26. To Rosa Mendes, head of customer operations

What does rule R8 say exactly? Please give the whole rule, including what triggers it and what the app should do when it applies.

*Why we asked: An unknown rule is a policy-breach risk; the app cannot cite or apply R8.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 27. To Rosa Mendes, head of customer operations

What does rule R9 say exactly? Please give the whole rule, including any exceptions and which rule wins when R9 conflicts with another.

*Why we asked: R9 could decide between conflicting outcomes; rule precedence matters when two rules apply to one ticket.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Sam Okoro, IT

Besides customer messages and approval.decided deliveries, which other events or scheduled jobs will the app receive or should it run — for example waiting-on-customer timeouts, daily reports, stock checks — and what should it do with each?

*Why we asked: The app must react to events nobody has described; a missed job means tickets sit unsolved or customers are never followed up.*

> Test mode only. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 29. To Tomás Reyes, finance lead

Your team numbered returns rules R1 to R11. We know R5, R6, R10 and R11. What does R1 say exactly — the whole rule, including any days, amounts or dates it names?

*Why we asked: The app must decide whether a return is inside the time window and what to do past it.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 30. To Tomás Reyes, finance lead

What does rule R2 say exactly — the whole rule, what triggers it, and the outcome it leads to (refund, credit, exchange, rejection)?

*Why we asked: The app needs every rule that picks between outcomes before it can decide a ticket on its own.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 31. To Tomás Reyes, finance lead

What does rule R3 say exactly — the whole rule, including any limits, what date they are counted from, and what happens beyond them?

*Why we asked: Missing rules leave the app guessing what to do when R3's condition is met.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 32. To Tomás Reyes, finance lead

What does rule R4 say exactly — the whole rule, and what the app should do in the cases it leaves open?

*Why we asked: The app must cover every case in the policy; R4 is still unknown.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 33. To Tomás Reyes, finance lead

What does rule R7 say exactly — the whole rule, including any items, categories, or situations it names, and what outcome it requires (for example excluded or final-sale items)?

*Why we asked: The app needs to know which goods are excluded or treated differently before refunding.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 34. To Ivy Chen, support team lead

When a return ticket is missing the order number, the item, or the reason, what exactly do you do — which question do you send, and how many days do you wait before following up or closing?

*Why we asked: The app must decide when to set waiting_on_customer and what to do if the customer never replies.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 35. To Ivy Chen, support team lead

How does your team keep from refunding twice when the same customer sends the same return request in two tickets, or a ticket is handled twice — what do you check before refunding?

*Why we asked: A duplicate ticket must not produce a second refund or exchange.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 36. To Sam Okoro, IT

When the helpdesk keeps returning 503 after retries, what should the app do — keep waiting, or hand the ticket to a person, and after how many tries?

*Why we asked: The app must know when to give up and route to a person instead of looping.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 37. To Ivy Chen, support team lead

Your team's rules are numbered R1 to R11. R1 and R9 are clear now. What does R2 say exactly — the whole rule, including what triggers it and the outcome it leads to?

*Why we asked: The app must apply the full returns policy to decide each request's outcome.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 38. To Ivy Chen, support team lead

What does rule R3 say exactly — the whole rule, including any time limits, what date they are counted from, and what happens beyond them?

*Why we asked: The app must decide past-limit requests on its own without a person.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 39. To Ivy Chen, support team lead

What does rule R4 say exactly — the whole rule, and what the app should do in the cases it leaves open?

*Why we asked: Missing R4 means the app may guess in some requests.*

> R4: final-sale items cannot be returned unless defective.

## 40. To Ivy Chen, support team lead

What does rule R7 say exactly — the whole rule, including any items, categories or situations it names (for example final-sale or excluded items), and what outcome it requires?

*Why we asked: The app must know which goods are excluded before offering refund, credit or exchange.*

> R4: final-sale items cannot be returned unless defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item.

## 41. To Ivy Chen, support team lead

What does rule R8 say exactly — the whole rule, including what triggers it and what the app should do when it applies?

*Why we asked: R8 is one of the rules the app must rest every decision on.*

> R8: a gift recipient gets store credit only.

## 42. To Ivy Chen, support team lead

Before refunding, what exactly does your team check so the same return is never refunded twice — for example when a customer sends the same request in two tickets, or a ticket is handled twice?

*Why we asked: The app must never refund twice for one return; zero policy breaches is the success measure.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 43. To Ivy Chen, support team lead

When a customer has not replied to a missing-information question, how many days do you wait before following up, and what happens then — follow up again, hand to a person, or close the ticket?

*Why we asked: R9 says ask the customer, but the app must know when to stop waiting and what to do.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 44. To Ivy Chen, support team lead

When the app replies to a customer, what must the reply contain besides the policy rule it cites — for example the refund amount, next steps, the return label — and how is it signed?

*Why we asked: Every automated reply is sent on its own with no person checking it.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 45. To Ivy Chen, support team lead

When you ask a customer for missing information (rule R9) and they don't reply, how many days do you wait before doing anything, and what is that thing — a follow-up, hand to a person, or close the ticket? Does the app need a timer/job for this, and does it use the waiting_on_customer status?

*Why we asked: Whether the app needs scheduled events and what it does on no reply.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 46. To Tomás Reyes, finance lead

For approvals over $250: what happens when the approval is denied, and what happens if no decision ever arrives? Does the ticket go to a person, or does the customer get a rejection reply? Also, is the $250 limit checked on each line refund separately or on the total of one ticket's refunds?

*Why we asked: The app must know what to do on denial or silence, and how to group amounts.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 47. To Rosa Mendes, head of customer operations

Rule R2 says day 31–60 gives store credit or an exchange. Who picks which — the customer in their request, or the app deciding? If the customer asks for a refund in that window, does the app offer credit/exchange instead, or reject?

*Why we asked: The app must decide what to offer when the request and the rule differ.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 48. To Sam Okoro, IT

On duplicate requests: besides the idempotency key on money calls, what should the app check before refunding when the same customer sends the same return in two separate tickets — for example, does the helpdesk link tickets, or should the app look for an already-solved return for the same order and line?

*Why we asked: Preventing a double refund across two tickets is a core policy-breach risk.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 49. To Rosa Mendes, head of customer operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 50. To Tomás Reyes, finance lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 51. To Ivy Chen, support team lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 52. To Sam Okoro, IT

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 53. To Tomás Reyes, finance lead

When a refund or credit approval over $250 is denied in #refund-approvals, should the ticket be handed to a person or should the app send a rejection reply to the customer?

*Why we asked: our default M19: If an approval requested under R10 is denied in #refund-approvals, do not issue the refund or credit; add an internal note recording the denial and set the ticket status to with_perso*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 54. To Rosa Mendes, head of customer operations

Under R2 (day 31 to 60), if a customer asks for a refund without choosing store credit or an exchange, should the app ask them which they prefer and wait, or default to store credit?

*Why we asked: our default M20: When a customer requests a return in the day 31 to day 60 window (R2) without specifying whether they want store credit or an exchange, ask the customer which they prefer, cite R2, se*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 55. To Ivy Chen, support team lead

When handing a ticket to a person, should the app set the status to with_person with an internal note, and should it also send a holding reply to the customer?

*Why we asked: our default M21: When handing a ticket to a person, set the ticket status to with_person, add an internal note explaining the reason and relevant policy clause, and move no money.*

> R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 56. To Sam Okoro, IT

How many times should the app retry a 503 from the help desk before stopping, and what should it do if retries are exhausted?

*Why we asked: our default M22: If help desk 503 errors persist after 3 retries, stop retrying, move no money, and leave the ticket for a person to handle.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.
