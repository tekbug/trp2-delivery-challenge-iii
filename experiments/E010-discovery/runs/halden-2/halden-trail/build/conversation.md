# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. To Rosa Mendes, head of customer operations

What are the core rules of your returns policy — within what days after delivery can a customer return an item, and what condition must the item be in?

*Why we asked: The app must decide every outcome from these rules; no policy is stated anywhere yet.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 2. To Rosa Mendes, head of customer operations

What does the policy say about who pays the return shipping? When is the return label free, and when is it charged to the customer?

*Why we asked: Decides when the app calls payments_label with free vs paid.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 3. To Tomás Reyes, finance lead

What is the approval limit above which a refund needs team chat approval? Is the limit on the refund amount alone, or on the refund plus shipping fee, or on the whole order?

*Why we asked: 0.3 says 'over our approval limit' but the number and what it counts are unstated.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 4. To Tomás Reyes, finance lead

When part of an order was already refunded earlier, does the approval limit count only the new amount, or the total refunded across all attempts?

*Why we asked: The app needs to know the baseline when a request arrives on a partly-refunded order.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 5. To Tomás Reyes, finance lead

When a refund is given, is the shipping fee on the order refunded too — always, never, or only in certain cases? What are those cases?

*Why we asked: payments_refund takes an optional shipping fee; the rule for including it is missing.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 6. To Tomás Reyes, finance lead

When and why would you offer store credit instead of a refund to the original payment method? Who chooses — the customer or the policy?

*Why we asked: Chooses between payments_credit and payments_refund.*

> Refunds go to the original payment method.

## 7. To Rosa Mendes, head of customer operations

Is there a limit on how many returns or refunds one customer can make — for example based on returns in the last N days? helpdesk_customer_returns gives that count, so what threshold applies and what happens when it is crossed?

*Why we asked: The tool exists but no rule for using it is stated.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 8. To Rosa Mendes, head of customer operations

Are there items that can never be returned or refunded, such as final-sale goods, gift cards, or worn items? How does the app recognise them on an order line?

*Why we asked: Needs a per-line exclusion rule; excluded items must route differently.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 9. To Rosa Mendes, head of customer operations

What counts as an outcome for a gift order — when the gift flag is set, who is refunded or contacted: the buyer or the recipient?

*Why we asked: Order data has a gift flag; policy for it is missing.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Ivy Chen, support team lead

What must every reply to the customer contain — for example the policy clause cited, the refund amount, next steps — and what tone and signature should replies use?

*Why we asked: 0.4 requires citing the policy; the wording, tone and sign-off are unstated.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 11. To Ivy Chen, support team lead

When a request is missing information — no order number, no reason for return, item not found on the order — what exactly should the app ask, and does the ticket go to waiting_on_customer?

*Why we asked: 0.2 says 'asks the customer when something is missing'; the ask and the ticket status are undecided.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 12. To Rosa Mendes, head of customer operations

For your success measure of routine tickets closed without the team touching them: which ticket outcomes count as 'closed' — solved only, or also waiting_on_customer — and how quickly do you expect them closed? Does a needed approval count against it?

*Why we asked: 0.5 defines success but its edges (waiting tickets, approvals) decide how the app should be tuned.*

> At least 70% of routine tickets closed without a person, and zero policy breaches. R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 13. To Ivy Chen, support team lead

Ivy, the core returns rules — how many days after delivery does a customer have to request a return, what condition must items be in, and how do you decide when a request is past that window?

*Why we asked: The app's main routing depends on the return window and condition rules; nobody has stated them yet.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 14. To Ivy Chen, support team lead

Are there items that can never be returned — final-sale goods, gift cards, worn or used gear — and how would the app recognise them on an order line?

*Why we asked: Decides whether a request is auto-rejected or processed.*

> R4: final-sale items cannot be returned unless defective. R8: a gift recipient gets store credit only.

## 15. To Tomás Reyes, finance lead

R5 says the label is free and shipping refunded when the return is 'our error'. How does the app know the return is our error — from the customer's stated reason alone, or does it need evidence (photo, order line mismatch)?

*Why we asked: Determines whether free label and shipping refund fire automatically or need human check.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 16. To Ivy Chen, support team lead

R11 lists reasons to hand a ticket to a person — injury, legal threat, open dispute, over 3 returns in 90 days. Where in the ticket does the app look for injury or legal threat, and what does 'hand to a person' mean concretely — a teamchat post, a helpdesk note, or setting the ticket to with_person?

*Why we asked: Routing and escalation mechanics are undefined.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 17. To Tomás Reyes, finance lead

When a customer asks to exchange instead of refund, what does the policy allow — any size, colour or item, or same item only? And when a replacement is requested but the item is out of stock, what should the app offer next?

*Why we asked: payments_exchange and payments_replacement outcomes need decision rules.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 18. To Ivy Chen, support team lead

When the gift flag is set on an order, who is refunded and who is contacted — the buyer or the recipient? Does the app reply to the ticket writer or to the buyer's email?

*Why we asked: Gift orders change refund target and reply address.*

> R8: a gift recipient gets store credit only. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 19. To Tomás Reyes, finance lead

R5 and R11 conflict on open payment disputes: R11 says hand to a person when there is an open dispute, but the app can see the dispute on the order. Should the app take no action at all on a disputed order, or can it still refund to the original payment method?

*Why we asked: Order of rules when multiple apply determines the outcome.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. Refunds go to the original payment method.

## 20. To Ivy Chen, support team lead

When the customer's email in the ticket matches no order (payments_find_orders returns nothing), the app asks them — but how long does it wait before following up or closing? Does the ticket stay waiting_on_customer forever?

*Why we asked: Timeout behaviour for waiting tickets is undefined.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 21. To Sam Okoro, IT

If the payments or helpdesk service is down or returns an error when the app tries to refund or reply, what should the app do — retry, stop, or tell the customer something?

*Why we asked: Failure handling for each external system.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 22. To Ivy Chen, support team lead

When the same customer sends two tickets about the same return, what should happen — merge, treat the second as duplicate, or process both? And how does the app avoid refunding the same line twice?

*Why we asked: Duplicate request handling prevents double refunds.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Tomás Reyes, finance lead

R6 caps refund at what was paid less anything already refunded. Are amounts rounded, and when a line was already partly refunded, can the customer still exchange or replace it, or is only the remainder refundable?

*Why we asked: Affects calculations with partial prior refunds.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 24. To Rosa Mendes, head of customer operations

The request says every decision must cite the policy part it rests on. What is the citation format — the R-numbers like R5, R6, R9, R10, R11, or something written for customers? Does the customer see the citation, or only an internal note?

*Why we asked: Reply content and audit trail depend on citation format.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 25. To Ivy Chen, support team lead

When a return request arrives more than 30 days after delivery, what does the app do — refuse with a reply citing R1, offer store credit instead, or hand it to a person? Is there any exception (e.g. our error under R5 still accepted after day 31)?

*Why we asked: Decides the outcome branch for late requests.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 26. To Ivy Chen, support team lead

R1 says items must be unused and in original condition. How does the app decide that from a ticket — does it take the customer's word, require a photo, or always hand to a person when the reason suggests the item was used or faulty?

*Why we asked: Decides whether condition checks are automatic or escalated.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 27. To Ivy Chen, support team lead

For exchanges: can the customer exchange for a different item or only a different size or colour of the same item? And is there any price difference handling — pay more, get refund of the difference, or nothing?

*Why we asked: Decides what payments_exchange calls are allowed and how amounts are handled.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Ivy Chen, support team lead

When a replacement is requested but the item is out of stock, what should the app offer the customer next — a refund, store credit, or an exchange — and is the choice the customer's or the policy's?

*Why we asked: Decides the fallback branch for out-of-stock replacements.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 29. To Ivy Chen, support team lead

When store credit is given (e.g. a gift recipient under R8), is the credit amount the same as the refund amount would be, or a different amount? And is the customer ever offered a choice between credit and refund?

*Why we asked: Decides amount and branch for payments_credit calls.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R8: a gift recipient gets store credit only.

## 30. To Ivy Chen, support team lead

On a gift order, the ticket may be written by the recipient but paid by the buyer. Who gets the helpdesk reply, who gets the store credit, and does the app ever need to contact the buyer's email address separately?

*Why we asked: Decides routing of replies and credit on gift-flagged orders.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R8: a gift recipient gets store credit only. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 31. To Ivy Chen, support team lead

When two tickets arrive for the same customer and the same order or return, what should happen with the second ticket — solve it as duplicate with a note, or wait for the first to finish? How does the app recognise 'the same return'?

*Why we asked: Prevents double refunds and decides duplicate handling.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 32. To Tomás Reyes, finance lead

For an approval under R10: who is asked — a fixed person, or the #refund-approvals channel — and while the app waits for the approval decision, does the ticket sit waiting_on_customer, with_person, or stay open? Should the customer be told a refund is pending?

*Why we asked: Decides the approval workflow, ticket status, and messaging.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 33. To Tomás Reyes, finance lead

A line was already partly refunded and the customer asks for an exchange or replacement on that same line. Is that allowed for the full item, only the remainder's value, or refused?

*Why we asked: Decides how prior partial refunds affect exchange and replacement.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 34. To Tomás Reyes, finance lead

Under R4, final-sale items can be returned if defective. How does the app know a line is final-sale and how does it know the defect is real — customer's word, photo, or a person? And does the defective final-sale item get a full refund or something else?

*Why we asked: Decides branch for final-sale lines and defect evidence.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 35. To Sam Okoro, IT

If payments or helpdesk returns an error after retries, or the delivery of an approval decision never arrives, what should the app do — post to a teamchat channel for humans, close the ticket, or leave it open? Which channel?

*Why we asked: Decides failure handling for each system.*

> Test mode only. Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 36. To Rosa Mendes, head of customer operations

For your 70% measure: is a ticket that ends waiting_on_customer for missing information counted as closed without a person, and is there a time limit before it counts against you? Should approved refunds still count as closed without a person?

*Why we asked: Decides what ticket states and paths the app should aim for.*

> At least 70% of routine tickets closed without a person, and zero policy breaches. R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 37. To Ivy Chen, support team lead

When the app has already asked the customer for a missing order number or reason (R9) and they never reply, how many days should the ticket stay waiting_on_customer before it is solved or handed to a person? Is there a set number of days?

*Why we asked: Decides what the app does with tickets that never get a reply*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 38. To Ivy Chen, support team lead

Two tickets arrive from the same customer for the same return: does the second one get solved as a duplicate with a note and no reply, or does the customer get a short reply? And how does the app recognise 'same return' — same customer and same order number and same lines?

*Why we asked: Prevents double replies and double refunds on repeated tickets*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 39. To Ivy Chen, support team lead

R5 refunds shipping when the return is our error (wrong item, damaged on arrival, defective). Does the app take the customer's stated reason as proof of our error, or does a wrong-item or damage claim need a photo or a person before R5 applies?

*Why we asked: Decides whether the app can refund shipping automatically or must hand over*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 40. To Ivy Chen, support team lead

For an exchange (R2): can the customer exchange for a different item entirely, or only a different size or colour of the same item? If the new item costs more or less than the returned one, is the difference charged or refunded?

*Why we asked: Controls how payments_exchange is called and what the reply promises*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 41. To Ivy Chen, support team lead

On days 31–60 the customer may get store credit or an exchange under R2 — who picks which one, the customer or the policy? If the customer picks, what is the default when they do not state a preference?

*Why we asked: Decides the outcome the app auto-issues in the 31–60 day window*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 42. To Ivy Chen, support team lead

When a replacement is out of stock (R3), the policy says refund the item in full — is that a refund to the original payment method, or is the customer offered credit or exchange as alternatives before the refund is issued?

*Why we asked: Decides the fallback outcome when payments_replacement reports out of stock*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 43. To Ivy Chen, support team lead

How does the app know a line is final-sale, and how does it know a line belongs to a kit — are these flags or fields on the order line the payments service returns, or something the customer says in the ticket?

*Why we asked: R4 and R12 depend on reading these markers from the order data*

> R4: final-sale items cannot be returned unless defective. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 44. To Tomás Reyes, finance lead

For R10 approvals: when the amount is above $250, does the app ask a fixed named person or post the request to the #refund-approvals channel via teamchat_request_approval? While waiting for approval.decided, should the ticket sit waiting_on_customer, with_person, or stay open, and should the customer be told the refund is pending?

*Why we asked: Controls the approval workflow and ticket status while it waits*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 45. To Tomás Reyes, finance lead

A line was already partly refunded under R6 and the customer now asks for an exchange or replacement of that same line: is that refused, allowed for the remainder's value, or handed to a person? If refused, which policy clause does the reply cite?

*Why we asked: Decides the outcome for partially refunded lines*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 46. To Tomás Reyes, finance lead

Are refund and credit amounts rounded, to the cent or to whole dollars? And when a customer both keeps the $8 label fee rule (R5 not applying) and gets a partial line refund, is the fee deducted from the refunded amount or charged separately?

*Why we asked: Exact amounts passed to payments_refund and payments_credit*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 47. To Rosa Mendes, head of customer operations

Every decision must cite the policy part it rests on (0.4): does the customer see the citation (like 'R1' or 'our 30-day returns policy') in the reply, or is the R-number only in an internal helpdesk note? What exact wording should the customer see?

*Why we asked: Sets the citation format in customer replies versus internal notes*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 48. To Sam Okoro, IT

If the payments or helpdesk service keeps failing after retries, or an approval decision never arrives, should the app post to a teamchat channel (which one?) and set the ticket to with_person so a human takes over? Does anything else need to happen to that ticket?

*Why we asked: Defines failure handling and escalation for stuck tickets*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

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
