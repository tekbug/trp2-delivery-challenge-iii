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

What are the possible outcomes for a return or refund request — for example refund, store credit, exchange, replacement, return label, refusal — and what decides which one the app gives? Please list each outcome and the rule that picks it.

*Why we asked: The app must choose an outcome automatically; the full set and decision rules are the core of the policy.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Rosa Mendes, head of customer operations

What is the time limit for returns — how many days does a customer have, and is it counted from the delivery date or the order date? What happens if a request comes in after the limit: is it always refused, or are there exceptions?

*Why we asked: The app must reject or accept requests based on this limit without a person.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Tomás Reyes, finance lead

For refunds: is the full amount of the line refunded, or do you hold back restocking fees, return shipping, or original shipping? How is any partial refund rounded or capped?

*Why we asked: Refund amounts and any deductions must be computed exactly by the app.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them. Refunds go to the original payment method.

## 8. To Tomás Reyes, finance lead

What is the approval limit for refunds, and is it per refund, per order, or per customer over some period? What currency and amount exactly?

*Why we asked: The app must know the exact threshold that triggers a teamchat approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 9. To Rosa Mendes, head of customer operations

What happens if a customer already got a partial refund, credit, exchange, or replacement for the same line before? Can they ask again, and how does the app combine it with the new request?

*Why we asked: The app must handle repeated requests on partially-refunded lines without over-refunding.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Ivy Chen, support team lead

Are any customers treated differently — for example by return history, account age, VIP status, or because the order was a gift and the buyer is not the person asking? What are the rules?

*Why we asked: The app must detect these cases and apply different rules automatically.*

> R8: a gift recipient gets store credit only.

## 11. To Rosa Mendes, head of customer operations

Are any items excluded or treated differently in the returns policy — for example final sale, used gear, food, or custom items? How does the app know which items these are?

*Why we asked: The app must refuse or route differently for excluded goods.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 12. To Rosa Mendes, head of customer operations

When an order has multiple lines and the customer asks to return only some, how are shipping fees and refunds handled for the remaining lines? Is anything different if they return everything?

*Why we asked: The app must compute refunds per line and decide when shipping is refunded.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 13. To Ivy Chen, support team lead

When a customer says an item arrived damaged, defective, wrong, or missing parts — what does the app do differently compared to a normal return? Does it need photos or proof, and what outcome (refund, replacement, free label) applies? We have R5 mentioned; does R5 cover all of this?

*Why we asked: Decides which flow a faulty-item ticket takes without guessing.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 14. To Rosa Mendes, head of customer operations

Besides the cases in R11 (injury/safety, legal threat, payment dispute, over 3 returns in 90 days), is there anything else that must always go to a person rather than being handled automatically? What about anything over a certain value, media attention, or chargebacks?

*Why we asked: The pass-to-human rules must be complete to hit zero policy breaches.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 15. To Ivy Chen, support team lead

When a request is missing something — no order number, an email with no orders found, a request that doesn't name which item — what should the app ask the customer, and how long does it wait before doing anything else?

*Why we asked: Determines the ask-and-wait flow before any refund action.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 16. To Ivy Chen, support team lead

If the same customer sends the same return request twice, or we get two tickets for one order, what should the app do — reply to both, close one, or process only the first? What if the second arrives after a refund was already issued?

*Why we asked: Prevents double refunds on duplicate tickets.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 17. To Sam Okoro, IT

What should the app do when each service fails — help desk 503 (you said retry: how many times, how long apart?), payments timing out mid-refund, or a ticket that won't set status? At what point does it hand over to a person instead?

*Why we asked: Live failures must have defined fallback behaviour.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 18. To Sam Okoro, IT

What scheduled jobs or events (not customer messages) should the app act on — things like approval.decided arriving from team chat, tickets with no customer reply, or daily reports? When do they run and what should the app do with each?

*Why we asked: Approvals arrive async; waiting-on-customer follow-ups need rules.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 19. To Ivy Chen, support team lead

How should replies to customers be written — tone, and must every reply contain certain things (policy citation, name, ticket number)? How are they signed, and do you use the customer's language if they write in Spanish or French?

*Why we asked: Every automated reply needs defined tone and required content.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 20. To Tomás Reyes, finance lead

We've heard R5, R6, R8, R10, R11. Nobody has told us what R1, R2, R3, R4, R7 and R9 say. Can you list what each of those rules states?

*Why we asked: R1–R4, R7, R9 are part of the policy the app must apply and cite.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 21. To Tomás Reyes, finance lead

Rosa deferred to colleagues, so I'm asking you: our policy numbering includes R2 and R4, and nobody has told me what they say. What does R2 state, and what does R4 state? One at a time if easier.

*Why we asked: R1, R3, R5-R11 are known; the app cannot cite the policy basis without R2 and R4.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 22. To Tomás Reyes, finance lead

R1 says 30 days from delivery for a full refund, and R3 covers defects for 1 year. What happens when a return request arrives after day 30 and the item is not defective — is it always refused, or is there an exception, and who decides?

*Why we asked: The app must know the outcome for every late non-defective request, which it currently has to guess.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Tomás Reyes, finance lead

R6 caps a refund at what was paid less anything already refunded. If a customer already got an exchange or a replacement for the same line, does that count toward the R6 limit? And can a customer ask again on a line that was already fully refunded?

*Why we asked: The app must combine earlier exchanges/replacements with a new request, and R6 does not say how.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 24. To Tomás Reyes, finance lead

A customer with an order of several lines returns only some of them. R6 caps the refund to those items, but is the original shipping fee refunded then only when R5 applies? And if they return every line, is that different in any way?

*Why we asked: Partial versus full returns decide whether shipping and the $8 label fee apply.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them. Refunds go to the original payment method.

## 25. To Ivy Chen, support team lead

You know the day-to-day cases. Are any items excluded or treated differently in returns — final sale, food, custom items, used gear? How would the app know which lines these are?

*Why we asked: The app must pick the right outcome per item; excluded item types are unknown.*

> R4: final-sale items cannot be returned unless defective.

## 26. To Ivy Chen, support team lead

Rosa said to ask colleagues. Besides R11 (injury/safety, legal threat, open dispute, more than 3 returns in 90 days), is there anything else that must always go to a person — for example a very high order value or media attention?

*Why we asked: The app needs the complete list of handover cases to avoid closing tickets it should not.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 27. To Ivy Chen, support team lead

If the same customer sends the same return request twice, or two tickets cover one order, what should the app do — process only the first, close one as a duplicate? And if the second arrives after a refund was already issued?

*Why we asked: Duplicate requests can cause double refunds; the app needs the rule.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Sam Okoro, IT

The help desk returns 503 and you said retry: how many retries and how far apart? And if payments times out mid-refund or a ticket won't set status even after retries, when does the app hand over to a person instead?

*Why we asked: Failure handling decides whether money calls are safe and when tickets escalate.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 29. To Rosa Mendes, head of customer operations

R1 gives a full refund for unused items within 30 days. When does the app give store credit or an exchange instead — is refund always the default, and are credit and exchange only offered when the customer asks or when a rule forces it (like R8 for gifts)?

*Why we asked: The app must decide the outcome to grant on every routine ticket; only R8 forces credit, nothing tells us the default.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 30. To Rosa Mendes, head of customer operations

A return request arrives after day 30 and the item is not defective and not final-sale. What exactly happens: is it refused, and what does the reply say — or can a person still allow it? This is the rule I believe may be R2.

*Why we asked: R1 only covers inside 30 days; the app needs the beyond-the-limit rule to handle late requests.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 31. To Rosa Mendes, head of customer operations

R6 caps refunds at what was paid, less anything already refunded. If a line already had an exchange or a replacement, does that count toward the R6 cap? And can a customer ask again on a line that was already fully refunded?

*Why we asked: The app must combine past exchanges/replacements/refunds with a new request without double-paying.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 32. To Rosa Mendes, head of customer operations

Your team references rules R1 through R11, but nobody has told me what R2 says. Can you state R2 in full, in your own words?

*Why we asked: Every decision must cite the policy part it rests on; a missing rule means guessing in cases it covers.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 33. To Rosa Mendes, head of customer operations

When a customer writes in Spanish or French, does the app reply in that language, or always in English? And does every reply need the ticket number, or just the policy clause name?

*Why we asked: The app writes to customers directly; language and required content are not yet decided.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 34. To Ivy Chen, support team lead

A duplicate request arrives after the refund was already sent. What does the app do — tell the customer the refund is done, or pass it to a person? And for two open tickets on one order, does it merge, close one, or answer both?

*Why we asked: 400 tickets a week guarantees duplicates; the app must know its action in each case.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 35. To Ivy Chen, support team lead

Under R9 the app asks the customer for the order number or matching email and takes no other action. How long does it wait with the ticket on waiting_on_customer before solving it, if the customer never answers?

*Why we asked: Tickets missing order info would otherwise stay open forever; the app needs the wait limit and closing rule.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 36. To Ivy Chen, support team lead

R10 puts refunds or credits above $250 to approval. Does an exchange or a replacement count toward that $250 too, or only money going back to the customer?

*Why we asked: The app must decide when to request approval; we don't know if replacements and exchanges are inside the limit.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 37. To Ivy Chen, support team lead

When a refund waits for approval in #refund-approvals and the decision comes back denied, what does the app reply to the customer, and what status does the ticket get? What happens if no decision ever arrives?

*Why we asked: The approval path has an outcome branch we have no rule for.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 38. To Ivy Chen, support team lead

You know the day-to-day tickets. When a customer returns only some lines of an order and R5 does not apply, is the $8 label fee deducted once for the whole return or once per line? And is it deducted from the refund or charged separately?

*Why we asked: Partial multi-line returns are common; the $8 fee scope changes refund amounts.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 39. To Sam Okoro, IT

On help desk 503s, you said retry. How many times, and how far apart? And if a payments call fails or times out mid-refund after the idempotency key was used, at what point does the app give up and hand the ticket to a person?

*Why we asked: Retry counts and handover thresholds decide whether tickets fail safely.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 40. To Sam Okoro, IT

Besides approval.decided deliveries, what other events or scheduled jobs should the app act on — for example auto-solving tickets that got no customer reply, or a daily report of tickets closed without a person? When do they run?

*Why we asked: The app runs on its own; events like no-reply timeouts and reports must be named to be handled.*

> Test mode only. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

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

## 49. To Ivy Chen, support team lead

When a refund or credit approval in #refund-approvals is denied, should the app hand the ticket to a person or send a refusal reply to the customer directly?

*Why we asked: our default M13: When an approval request in #refund-approvals is denied, do not issue the refund or store credit; add an internal note recording the denial and hand the ticket over to a person with s*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 50. To Ivy Chen, support team lead

When a duplicate ticket arrives for the same order or for a line already refunded, should the app hand it to a person or reply to the customer directly?

*Why we asked: our default M15: If a duplicate return request arrives for an order or line that already has an open ticket or a completed refund, credit, exchange, or replacement, do not issue another refund or cred*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 51. To Sam Okoro, IT

How many times and at what interval should we retry help desk 503s, and should persistent help desk or payments failures hand the ticket to a person?

*Why we asked: our default M21: If help desk 503 retries are exhausted (after 3 retries) or a payments call fails or times out, stop without moving additional money, add an internal note if possible, and hand the ti*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.
