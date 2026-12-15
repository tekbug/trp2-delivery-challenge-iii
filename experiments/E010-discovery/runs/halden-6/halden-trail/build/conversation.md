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

What are the possible outcomes when a customer asks for a return or refund — for example refund, credit, exchange, replacement, label only, refusal — and what makes the app choose one over another?

*Why we asked: The app must decide between refund/credit/exchange/replacement on its own; this defines the decision table.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Rosa Mendes, head of customer operations

How many days after delivery can a customer still return something, counted from which date, and what happens if the request comes in after that?

*Why we asked: Every ticket needs a time limit check; need the exact window and the late-request outcome.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Tomás Reyes, finance lead

What is the approval limit in money for refunds, and is it per order, per line, or per ticket?

*Why we asked: 0.3 says refunds over the limit need approval; the app needs the exact amount and what it counts against.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 8. To Rosa Mendes, head of customer operations

Do customers pay return shipping, and if so is the fee taken from the refund or charged separately? Is it different for exchanges or replacements?

*Why we asked: payments_refund and payments_label need to know how shipping fees are handled.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 9. To Rosa Mendes, head of customer operations

What should the app do if the customer already got a refund, credit, exchange or replacement for the same line before?

*Why we asked: The app must not double-refund on repeat or partially-processed requests.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Rosa Mendes, head of customer operations

Are some customers treated differently — for example high return history, gift orders, or account age — and what different rule applies to each?

*Why we asked: helpdesk_customer_returns and the gift flag on orders suggest special handling; need the rules.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 11. To Tomás Reyes, finance lead

Are any items or categories excluded from refunds or returns (e.g. final sale, used items), and what should the app do when a request involves one?

*Why we asked: The app must recognize excluded goods and pick the right refusal path.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 12. To Ivy Chen, support team lead

What must a request include before the app can act — e.g. order number, which item, reason — and what should it ask the customer for when something is missing?

*Why we asked: 0.2 says the app asks the customer when something is missing; need to know what and how.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 13. To Rosa Mendes, head of customer operations

How should the app handle a request that covers several items from one order — does it treat each line separately, and can one line be refunded while another gets an exchange?

*Why we asked: Determines per-line vs per-order decisions and which actions apply to multi-item requests*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 14. To Ivy Chen, support team lead

When an item arrives damaged, faulty, incomplete, or not what was ordered, what should the app do differently — full refund, replacement, free label, or something else? What reason text counts as 'damaged or faulty'?

*Why we asked: Core policy branch for fault-based vs ordinary returns*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R7: an item returned without parts it was sold with gets a 15% deduction on that item.

## 15. To Ivy Chen, support team lead

For items that arrived damaged or wrong, who pays the return shipping — does the app make a free return label, or one at the customer's cost?

*Why we asked: Decides payments_label free vs paid in fault cases*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 16. To Tomás Reyes, finance lead

When a refund or credit needs approval over $250 and the decision comes back in team chat, what should the app do if approval is granted, and what if it is denied?

*Why we asked: Defines follow-up actions after approval.decided arrives*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 17. To Tomás Reyes, finance lead

While a refund waits for approval, should the ticket sit as waiting_on_customer, with_person, or something else, and should the customer be told about the wait?

*Why we asked: Sets ticket status and customer messaging during pending approvals*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 18. To Rosa Mendes, head of customer operations

Besides refunds over $250, which kinds of requests must always go to a person rather than being handled automatically — for example open payment disputes, suspected fraud, or angry customers?

*Why we asked: Defines escalation rules beyond the approval limit*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 19. To Rosa Mendes, head of customer operations

If the same customer sends the same return request twice — two tickets, or the same ticket again — should the app act on both or detect the repeat? How should it check?

*Why we asked: Prevents double refunds from duplicate tickets*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 20. To Sam Okoro, IT

Besides the help desk returning 503, what should the app do when the payments service fails — for example a refund call errors after it may have gone through — and how many times should it retry before giving up?

*Why we asked: Determines retry and fallback behavior to avoid duplicate or lost refunds*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 21. To Ivy Chen, support team lead

What messages will customers get from the app — for example when we offer a refund, ask for a missing order number, or refuse a return? What must every message contain, and how should it be signed?

*Why we asked: Every automatic reply and question to customers depends on this.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 22. To Rosa Mendes, head of customer operations

Your team's rules are numbered — R1 to R11. We already have R3, R7, R9, R10, R11. What do R1, R2, R4, R5, R6 and R8 say?

*Why we asked: The app must cite the policy part behind each decision.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 23. To Sam Okoro, IT

Besides customer messages and approval decisions, what events or scheduled jobs will this app receive or need to run — for example items arriving back, labels expiring, or daily reports — and what should it do for each?

*Why we asked: The app must handle each event type on its own after launch.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 24. To Tomás Reyes, finance lead

R10 says a refund or credit above $250 needs approval. Is $250 counted per line, per refund action, or per ticket when several lines are refunded together? And does the amount include the shipping fee?

*Why we asked: Deciding when to call teamchat_request_approval depends on the exact limit and what it is counted over.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 25. To Tomás Reyes, finance lead

When we give store credit with payments_credit, the amount is not checked against what was paid. How much credit should the app offer for a line — full price, price minus deductions, or something else — and when is credit chosen over a refund?

*Why we asked: Choosing between payments_refund and payments_credit and the amount both depend on this.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 26. To Ivy Chen, support team lead

What is your return window — how many days after delivery can a customer still return something, counted from which date, and what happens if the request comes in after that? Which policy number (R1, R2, R4, R5, R6 or R8) covers it?

*Why we asked: Whether to refund, refuse, or ask a person depends on the window and what lies beyond it.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R4: final-sale items cannot be returned unless defective. R8: a gift recipient gets store credit only.

## 27. To Ivy Chen, support team lead

R11 says more than 3 returns in the last 90 days goes to a person. Is 3 counted from the ticket's date, and does a rejected or cancelled request count as a return? Where exactly is the boundary — is 4 the hand-over point?

*Why we asked: The count and its start point decide whether helpdesk_customer_returns triggers a hand-over.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 28. To Rosa Mendes, head of customer operations

What do you owe a customer whose item was fine but they changed their mind — full refund, refund minus return shipping, credit, or refusal? And is that different for gift orders, which payments_get_order flags?

*Why we asked: This is the most common routine case; the default outcome and gift handling both hang on it.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 29. To Ivy Chen, support team lead

Your team's rules are numbered R1 to R11, and we now know most of them. Nobody has yet said what R6 says. Please tell us R6 in full, including any exact limits and exceptions.

*Why we asked: R6 may decide between outcomes; without it we would guess.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 30. To Rosa Mendes, head of customer operations

R11 says more than 3 returns in 90 days goes to a person. For a repeat request: if the same customer sends the same return request twice (two tickets, or the same ticket again), should the app act on both or detect the repeat? How should it detect it, and what should it do with the second one?

*Why we asked: Two refunds for one return would break the policy.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 31. To Tomás Reyes, finance lead

If a payments_refund call errors but may have gone through, what should the app do — check the order again, retry, or stop and hand to a person? How many times should it retry before giving up?

*Why we asked: A refund error can cause double refunds or a lost refund.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 32. To Tomás Reyes, finance lead

When an approval decision comes back denied, should the customer be told, and what exactly should the app do with the ticket? When granted, should the refund go out right away, and is the grant itself the permission for the amount only or the whole ticket?

*Why we asked: Defines the app's behaviour after approval.decided.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 33. To Tomás Reyes, finance lead

When a refund or credit is waiting for approval, should the ticket sit as waiting_on_customer, with_person, or something else? Should the customer be told about the wait?

*Why we asked: Ticket status and customer reply depend on this.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 34. To Tomás Reyes, finance lead

When the app gives store credit with payments_credit, how much credit should it give for a line — full price, price minus deductions like the R7 15%, or something else? And when is credit chosen instead of a refund — only on days 31–60 and for gift recipients, or in other cases too?

*Why we asked: payments_credit does not check the amount, so the app must compute it.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 35. To Rosa Mendes, head of customer operations

If a customer already got a refund, credit, exchange or replacement for the same line before, and asks again — should the app refuse, ask what changed, or hand to a person? Does it matter if the new reason is different, e.g. now claiming it is defective?

*Why we asked: Repeated action on the same line risks double refunds.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 36. To Ivy Chen, support team lead

For items that arrived damaged or wrong, does the app make a free return label, or one at the customer's cost — and does the app even need the item back before it refunds, or does it refund first in some cases?

*Why we asked: Decides label choice and refund timing for defective items.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 37. To Ivy Chen, support team lead

Your rules are numbered R1 to R11 and nobody has yet told us what R6 says. Please state R6 in full, with its exact limits, what it is counted from, and any exceptions.

*Why we asked: R6 is a policy rule the app must apply; without it we would guess and risk a policy breach.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 38. To Ivy Chen, support team lead

R11: is 4 the exact hand-over point for returns in the last 90 days? Is 3 counted from the ticket date, and do rejected or cancelled requests count as returns?

*Why we asked: The app must decide from helpdesk_customer_returns whether a ticket goes to a person; the boundary decides it.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 39. To Rosa Mendes, head of customer operations

If a customer already got a refund, credit, exchange or replacement for the same line and asks again, should the app refuse, ask what changed, or hand to a person? Does a new reason (now claiming defective) change this?

*Why we asked: The app must know how to treat a second request on the same order line to avoid double refunds.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 40. To Ivy Chen, support team lead

If the same customer sends the same return request twice (two tickets, or the same ticket again), should the app act on both or detect the repeat? How should it detect it, and what should it do with the second one?

*Why we asked: Duplicate tickets could cause double refunds; the app needs a rule for detecting and handling them.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 41. To Tomás Reyes, finance lead

When an approval decision comes back: if granted, does the refund go out right away, and does the grant cover only the amount asked or the whole ticket? If denied, should the customer be told, and what happens to the ticket?

*Why we asked: The app must act correctly on approval.decided, granted or denied, and set the ticket status.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 42. To Tomás Reyes, finance lead

While a refund or credit waits for approval, should the ticket sit as waiting_on_customer, with_person, or something else? Should the customer be told about the wait?

*Why we asked: The app must set a status and possibly reply while the approval is pending.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 43. To Sam Okoro, IT

If a payments_refund or payments_credit call errors but may have gone through, what should the app do — re-check the order, retry, or hand to a person — and how many times should it retry before giving up?

*Why we asked: Failed money calls with unknown outcomes could double-refund or lose refunds; the app needs the recovery rule.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 44. To Ivy Chen, support team lead

When the app gives store credit with payments_credit, how much should it give for a line — full price, or price minus deductions like the R7 15%? And is credit chosen only on days 31–60 and for gift recipients, or in other cases too?

*Why we asked: payments_credit does not check the amount against what was paid; the app must compute the credit itself.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R8: a gift recipient gets store credit only.

## 45. To Rosa Mendes, head of customer operations

Your team's rules are numbered R1 to R11. Everyone has told us R1–R5, R7–R11 except R6. What does R6 say in full, including its exact limit, what it is counted from, its exceptions, and which rule wins when R6 conflicts with another rule?

*Why we asked: R6 is the only policy rule the app cannot apply yet; every ticket matching it would be handled blind.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 46. To Tomás Reyes, finance lead

Nobody has yet said what rule R6 says. Your team numbers its rules R1 to R11 and we have all but R6. Please state R6 in full — its exact limit, what it is counted from, and any exceptions.

*Why we asked: R6 is a gap in the policy the app must apply on every refund request.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 47. To Rosa Mendes, head of customer operations

When an approval decision comes back from #refund-approvals: if granted, does the refund go out right away and does the grant cover only the amount asked or the whole ticket? If denied, should the customer be told, and what happens to the ticket?

*Why we asked: The app must act on approval.decided deliveries with no person to ask later.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 48. To Rosa Mendes, head of customer operations

R11 says more than 3 returns in the last 90 days goes to a person. Is 4 the exact hand-over point? Do rejected or cancelled requests count as returns, and is the 90 days counted back from the ticket's date?

*Why we asked: The app must decide the exact boundary when it counts returns before acting.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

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

While a refund or credit over $250 waits for approval, should the ticket stay with_person and should the customer be told about the wait?

*Why we asked: our default M18: While a refund or credit over $250 waits for approval, set the ticket status to with_person, record the pending approval in an internal note, and do not promise the refund to the cust*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 54. To Tomás Reyes, finance lead

When an approval in #refund-approvals is denied, should the app hand the ticket to a person without replying, or send a specific refusal to the customer?

*Why we asked: our default M19: When an approval in #refund-approvals is denied, move no money, add an internal note with the denial, and leave the ticket with_person for staff to follow up.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 55. To Sam Okoro, IT

How many times should the app retry a 503 or payment error before giving up and handing the ticket to a person?

*Why we asked: our default M20: If a help desk or payment call still fails after retries, stop without issuing further money calls, add an internal note with the error, and set the ticket status to with_person.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.
