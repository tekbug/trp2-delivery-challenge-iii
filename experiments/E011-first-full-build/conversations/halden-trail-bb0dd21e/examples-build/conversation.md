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

What are every kind of return or refund request the app will meet, and what makes it choose refund, credit, exchange, replacement, or asking the customer more? Please list the request types and what decides between them.

*Why we asked: The app must pick an outcome for each ticket; without this list we cannot route anything.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Rosa Mendes, head of customer operations

Is there a time limit on returns, such as 30 days? When exactly is that counted from — the delivery date, the order date, or the date of the request? And what happens when a request comes in beyond the limit?

*Why we asked: Deciding whether a request is eligible depends on the limit and its start date.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Tomás Reyes, finance lead

What does a full refund include — item price only, or also the shipping fee the customer paid? Who pays for return shipping, and when do we charge the customer for a return label versus send it free?

*Why we asked: The app decides amounts and label costs on every refund.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 8. To Rosa Mendes, head of customer operations

What should the app do when part of an order was already refunded, returned, or exchanged before? For example, does a second return of the same line have different rules?

*Why we asked: Refunding an already refunded line could break policy or double-pay.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 9. To Tomás Reyes, finance lead

Do we treat customers differently based on their return history or other factors? For example, does a customer with many returns in the last 90 days get a stricter policy, or go to a person?

*Why we asked: The app has a tool to count past returns; we need the threshold and consequence.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Rosa Mendes, head of customer operations

Are there specific items, categories, or situations that can never be returned or refunded — like used gear, clearance, or gift orders? What is on that list?

*Why we asked: The app must recognize excluded items before offering any outcome.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 11. To Tomás Reyes, finance lead

What is the approval limit for refunds? Exact amount in what currency, and is it per line, per order, or per request? What happens to the ticket while we wait for the approval to come back?

*Why we asked: 0.3 requires approval above a limit; we need the number and waiting behaviour.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 12. To Rosa Mendes, head of customer operations

What kinds of tickets should always go to a person no matter what, even if the policy could be applied automatically — for example, angry customers, threats to chargeback, or VIP accounts?

*Why we asked: Defines the pass-to-team cases beyond policy limits.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 13. To Rosa Mendes, head of customer operations

You have quoted policy rules as R5, R10 and R11. I still need the others: can you tell me what rules R1, R2, R3, R4, R6, R7, R8 and R9 say, one by one?

*Why we asked: These rule numbers clearly map to a written policy the app must apply and cite in every decision; we cannot build without their text.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 14. To Ivy Chen, support team lead

You work the return tickets every day. What are the kinds of return or refund requests you see, and what makes the difference between answering with a refund, store credit, an exchange, a replacement, or a question back to the customer?

*Why we asked: Rosa would not enumerate request types; the app must classify each incoming ticket into one of these outcomes.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 15. To Rosa Mendes, head of customer operations

Is there a time limit for making a return? Exactly how many days, counted from which date (delivery, order, or the date the customer writes in)? And what happens when a request arrives past that limit?

*Why we asked: Every ticket needs the window checked; the start date and the beyond-limit outcome both change what the app does.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 16. To Tomás Reyes, finance lead

You said the label is free for our errors and $8 otherwise. For the refund itself: is the item price refunded in full, and is any amount rounded or capped? When should the app choose store credit instead of a refund, or is that only the customer's choice?

*Why we asked: The refund/credit decision and exact amounts to send to payments_refund and payments_credit depend on this.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 17. To Ivy Chen, support team lead

Sometimes the same customer writes twice about the same return, or the same event arrives twice. What should happen on the second one — should the app ignore it, answer it again, or something else? And what if the customer answers their own ticket with more information?

*Why we asked: Double refunds are exactly the policy breach the client fears; the app needs a rule for duplicate requests.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 18. To Ivy Chen, support team lead

When a request comes in missing something — no order number, an email that matches no order, or an order whose lines do not match what the customer says — what do you do? What exactly do you ask the customer for, and when do you give up and close it?

*Why we asked: payments_find_orders will often return nothing or a mismatch; the app must know what to ask and when to stop.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 19. To Rosa Mendes, head of customer operations

When we write back to a customer about a refund or return: what tone should it be, what must every message contain (order reference, policy rule, amounts?), how is it signed, and are there things we must never write?

*Why we asked: Every automated reply goes out under Halden Trail's name; we need the required content and signature to compose helpdesk_reply messages.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 20. To Sam Okoro, IT

You said the helpdesk sometimes returns 503 and to retry. How many times and how far apart? And besides ticket messages and approval.decided, are there other events or scheduled jobs the app should expect — like a return not arriving, or an approval that never comes back?

*Why we asked: The app runs on its own; it must know retry limits, what event deliveries arrive, and what to do when an approval decision never shows up.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 21. To Rosa Mendes, head of customer operations

Your team has quoted policy rules by number. What does rule R1 say? Please give its exact wording, and tell me what it leaves open — any limit, exception, or what counts from when.

*Why we asked: The app must name the policy clause behind every decision; R1 is still unknown and could be a core routing rule.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 22. To Rosa Mendes, head of customer operations

What does rule R4 say? Please give its exact wording, including any exact amounts, limits, and what happens when two rules apply at once.

*Why we asked: Rule R4 is quoted nowhere; a decision may rest on it and the app cannot act or explain without it.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Tomás Reyes, finance lead

What does rule R7 say? Please give its exact wording — any amounts, who pays, and any exceptions.

*Why we asked: Money decisions must cite the right rule; R7 is finance-side and still unknown.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 24. To Tomás Reyes, finance lead

What does rule R8 say? Please give its exact wording, including who it applies to and what happens at its limit or beyond it.

*Why we asked: R8 is the last unquoted finance rule; refunds may hinge on it.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 25. To Ivy Chen, support team lead

You work these tickets daily. When a customer returns only part of an order — one line of several, or a partial quantity of a line — what happens to the other lines and to the shipping fee? And when items were bought together as a bundle or set, can one part be returned alone?

*Why we asked: Decides how the app refunds line-by-line, handles quantity, and whether bundles force all-or-nothing returns.*

> R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 26. To Ivy Chen, support team lead

For returns that are our fault or the item's fault — wrong item sent, damaged on arrival, defective, or an item missing from the box — what exactly does the app offer in each case, and which rule covers each one? Does the customer choose between refund, replacement and exchange, or do we?

*Why we asked: These are the highest-volume fault cases; the app must pick the right remedy and cite the right rule.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 27. To Sam Okoro, IT

When the helpdesk or payments service fails — besides the 503 retry you mentioned, how many times and how far apart should the app retry? If a refund call fails after retries, or the response is unclear, what should the app do with the ticket so nothing is charged or closed by mistake?

*Why we asked: The app acts on live money calls; failed or ambiguous payments calls must have a defined fallback.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 28. To Sam Okoro, IT

Besides ticket messages and approval.decided, are there other events or scheduled jobs the app should handle — for example a return label used but no item arriving, an approval that never comes back, or a nightly job? What comes, when, and what should the app do with each?

*Why we asked: Unreceived returns and stuck approvals need a defined path, or tickets hang or close wrongly.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 29. To Ivy Chen, support team lead

Your team quotes policy rules by number. What does rule R1 say, in its exact wording? Please include any limits, exceptions, and what it is counted from.

*Why we asked: R1 is likely the base rule that decides what a routine return gets; the app cannot pick an outcome without it.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 30. To Ivy Chen, support team lead

What does rule R4 say, in its exact wording? I need any exact amounts, limits, exceptions, and what happens when R4 and another rule both apply — which one wins?

*Why we asked: R4 is still unknown and probably decides between refund, credit or exchange for routine cases.*

> R4: final-sale items cannot be returned unless defective. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 31. To Tomás Reyes, finance lead

What does rule R7 say, in its exact wording? You have quoted R5, R6 and R10 — I need R7's amounts, who pays, and any exceptions.

*Why we asked: The app cannot compute any refund correctly without R7's exact wording.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 32. To Tomás Reyes, finance lead

What does rule R8 say, in its exact wording? Please include who it applies to, its exact limit, what happens at and beyond the limit, and any exceptions.

*Why we asked: R8 is unknown and likely governs fees, caps or rounding on refunds.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 33. To Ivy Chen, support team lead

Ivy, on the day window: R2 speaks of day 31 to day 60 and R3 of 1 year. Which date is day 1 — the delivery date, the order date, or the date the customer writes in? And on day 31 to day 60, who picks between store credit and an exchange — us or the customer?

*Why we asked: The day count changes which rule applies to every ticket; who chooses changes what the app offers.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 34. To Ivy Chen, support team lead

You said replies are plain and short, name the clause, and are signed "Halden Trail Support". What must every message also contain — order number, amounts, next steps? Is there anything we must never write to a customer, like promising a refund before it is processed?

*Why we asked: The app writes every reply itself; it needs the fixed content and the forbidden lines.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 35. To Ivy Chen, support team lead

When the same customer sends the same return request again — a second ticket or a follow-up on the same one — what should the app do: ignore it, answer with the same decision, or check whether the refund already went through? And when a customer replies to their ticket with the missing order number, does the app then act on it automatically?

*Why we asked: 400 tickets a week means duplicates; a wrong move here double-refunds or ignores a real answer.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 36. To Ivy Chen, support team lead

Under R9 we ask the customer when no order number or matching email is found. How long do we wait for their answer before giving up, and what happens to the ticket then — solved, or with a person? Same question for a return label sent but no item ever arriving.

*Why we asked: The app must decide when to stop waiting and what status to leave the ticket in.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 37. To Ivy Chen, support team lead

You have quoted R1 through R6, R9, R10, R11 and R12. What does rule R7 say, in its exact wording? Please include any exact amounts, who it applies to, and any exceptions or limits.

*Why we asked: R7 is still unknown and the app must name the policy clause behind every refund, credit or exchange decision.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 38. To Ivy Chen, support team lead

What does rule R8 say, in its exact wording? Please include who it applies to, its exact limit, what happens at and beyond the limit, and which rule wins when R8 and another rule both apply.

*Why we asked: R8 is still unknown; the app needs its content and precedence to decide refund or credit outcomes correctly.*

> R8: a gift recipient gets store credit only. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 39. To Tomás Reyes, finance lead

When a second ticket or follow-up arrives for a return whose refund, credit or exchange was already issued, what should the app do — answer with the previous decision, check whether the refund already went through, or something else? And what if a refund call fails after retries?

*Why we asked: No one has said how to handle duplicate requests or failed money calls, so the app risks double refunds or wrongly closed tickets.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 40. To Tomás Reyes, finance lead

On a partial return of one line or part of a line: is the item price refunded in full for that part, and is any amount rounded? When a customer asks for a refund but the policy allows only store credit (day 31-60), which do we give — and does the customer get a choice between credit and exchange?

*Why we asked: R2 does not say who picks credit vs exchange, and partial-quantity refund amounts and rounding are still open.*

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

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 46. To Tomás Reyes, finance lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 47. To Rosa Mendes, head of customer operations

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 48. To Tomás Reyes, finance lead

When a refund or credit request in #refund-approvals is denied, should the app hand the ticket to a person or send a denial reply to the customer?

*Why we asked: our default M19: If an approval request in #refund-approvals is denied, move no money, make no promise to the customer, add an internal note with the denial, and set the ticket to with_person.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 49. To Sam Okoro, IT

If a help desk or payments call still fails after retries, should the app add an internal note and hand the ticket to a person?

*Why we asked: our default M20: If a help desk or payments call still fails after retries, do not mark the ticket solved or promise a refund; add an internal note describing the failure and set the ticket to with_pe*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 50. To Ivy Chen, support team lead

Under R2 (day 31 to 60), if the customer does not say whether they want store credit or an exchange, should the app ask them before issuing either?

*Why we asked: our default M21: Under R2 (day 31 to day 60), if the customer has not specified whether they want store credit or an exchange, ask the customer to choose (and specify the replacement size, colour, or *

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.
