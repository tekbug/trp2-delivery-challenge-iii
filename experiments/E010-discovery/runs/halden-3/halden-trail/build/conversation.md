# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. To Rosa Mendes, head of customer operations

Can you walk me through your returns policy: what are the basic conditions a return must meet to be accepted (time since delivery, item condition, item types excluded)?

*Why we asked: The app must decide accepted vs rejected per ticket.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 2. To Tomás Reyes, finance lead

What is the approval limit above which a refund needs team approval, and is it per refund, per order, or per customer?

*Why we asked: Controls when teamchat_request_approval fires and rounding near the limit.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 3. To Tomás Reyes, finance lead

When part of an order line was already refunded or credited earlier, how should the app compute what is still refundable?

*Why we asked: Avoids over-refunding on repeat requests.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 4. To Rosa Mendes, head of customer operations

When is store credit offered instead of a refund, and when is an exchange or replacement offered instead?

*Why we asked: Decides which payments action the app takes.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 5. To Ivy Chen, support team lead

What counts as an 'odd one' that must always go to a person, rather than being handled automatically?

*Why we asked: Defines the escalation list for the app.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Tomás Reyes, finance lead

How are shipping fees handled: when is shipping refunded, when is a return label free vs customer-paid, and when is a restocking or return fee charged?

*Why we asked: Money amounts the app must add or deduct.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. Refunds go to the original payment method.

## 7. To Ivy Chen, support team lead

When a customer's message is missing something (e.g. no order number or no reason given), what exactly should we ask for, and how long do we wait before chasing or closing?

*Why we asked: Drives helpdesk_reply and waiting_on_customer flow.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 8. To Rosa Mendes, head of customer operations

How do you want replies to customers worded — tone, must-include elements like the policy section, and how are they signed?

*Why we asked: Every automated reply depends on this.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 9. To Ivy Chen, support team lead

You've told me R1 and R9. By name, what do rules R2, R3, R4, R7 and R8 say? If you don't know one, just say so for that one.

*Why we asked: The app must apply every policy rule; these five are unnumbered and unknown.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R4: final-sale items cannot be returned unless defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R8: a gift recipient gets store credit only. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 10. To Tomás Reyes, finance lead

Do you know what any of rules R2, R3, R4, R7 or R8 say? If yes, tell me each one you know by name.

*Why we asked: Ivy may not know all five; Tomás may hold the finance ones.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 11. To Tomás Reyes, finance lead

R6 says an $8 label fee is deducted once per return. Deducted from what exactly — the refund amount, store credit, or charged to the customer's payment method? And is it deducted when the return is our error?

*Why we asked: Refund math depends on what the fee is netted against.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them. Refunds go to the original payment method.

## 12. To Tomás Reyes, finance lead

For refunds over $250 waiting in #refund-approvals: if approval is denied or never arrives, what should the app do with the ticket, and how long should it wait?

*Why we asked: The app must handle the no-answer and no outcomes of approvals.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 13. To Ivy Chen, support team lead

When is store credit given instead of a refund, and when are exchange or replacement offered instead? Name the exact conditions for each.

*Why we asked: Decides which of payments_refund, payments_credit, payments_exchange, payments_replacement the app calls.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 14. To Ivy Chen, support team lead

When a return falls outside the policy (e.g. day 31, or used item), what outcome does the app give the customer — decline outright, offer something partial, or pass to a person?

*Why we asked: Covers the beyond-the-limit case and the odd-one boundary.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 15. To Ivy Chen, support team lead

How many returns in the last N days makes a customer special, and what does the app do then? Is there a fraud or repeat-abuse rule, and what is N?

*Why we asked: helpdesk_customer_returns exists; the app needs the threshold and resulting action.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 16. To Sam Okoro, IT

When the helpdesk or payments systems fail or return an error mid-process (e.g. refund fails after a reply was sent), what should the app do — retry, post to teamchat, leave the ticket open?

*Why we asked: System failures during live action need a defined fallback.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 17. To Ivy Chen, support team lead

Q11 said the $8 label fee is deducted once per return. From what is it deducted — the refund, the store credit, or is it charged to the customer's card? Is it taken when the return was our error, or never then?

*Why we asked: Refund and credit math depends on where the $8 comes from.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 18. To Ivy Chen, support team lead

For a refund over $250 waiting in #refund-approvals: what should the app do if approval is denied, and how long should it wait if no decision arrives? Who chases it?

*Why we asked: Approval flow and ticket handling depend on this.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 19. To Ivy Chen, support team lead

What tickets must always go to a person, by name? For example: angry or legal threats, open payment disputes, suspected fraud, requests the policy doesn't cover, amounts over some ceiling. Give the list.

*Why we asked: Decides which tickets the app never auto-closes.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 20. To Ivy Chen, support team lead

When an order has an open dispute on it, what should the app do — refund anyway, refuse, or pass to a person?

*Why we asked: Refunding into an open dispute has real money consequences.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 21. To Ivy Chen, support team lead

If a customer keeps making returns, at what count in what window should the app treat them as special, and what does it do then — pass to a person, or something else?

*Why we asked: helpdesk_customer_returns exists; its threshold and action are undefined.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 22. To Ivy Chen, support team lead

If an email matches several orders, or the order number the customer gives doesn't match the items they name, what should the app do?

*Why we asked: Order matching decides which lines are refundable.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 23. To Rosa Mendes, head of customer operations

How should replies to customers be written: tone, what each reply must include (the policy rule?), and how are they signed — a team name, a person's name, or something else?

*Why we asked: Every automated reply depends on this.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 24. To Sam Okoro, IT

What scheduled jobs or timed events should the app run besides chasing missing info — for example auto-closing tickets left waiting_on_customer, or expiring approvals? And how long before a waiting_on_customer ticket is closed?

*Why we asked: Ticket lifecycle and time-based actions depend on this.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 25. To Rosa Mendes, head of customer operations

R11 aside: how should our replies to customers be written? Tone, what each reply must contain (do we cite the policy rule by name, like "R1"?), and how is it signed — a team name, "Halden Trail Support", or something else?

*Why we asked: Every automated reply the app sends depends on this.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 26. To Rosa Mendes, head of customer operations

When a return falls outside policy — say a used item, or day 61 with no defect — does the app decline outright, offer anything partial, or hand it to a person?

*Why we asked: Decides the outcome branch for out-of-policy returns.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 27. To Rosa Mendes, head of customer operations

R6: the $8 label fee is deducted once per return. Deducted from what exactly — the refund amount, the store credit, or charged to the customer's payment method? And is it never taken when the return was our error (wrong, damaged, defective)?

*Why we asked: Every refund or credit computation needs to know where the $8 comes from.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Rosa Mendes, head of customer operations

For a refund over $250 waiting in #refund-approvals: what should the app do if approval is denied, and how long should it wait with no decision before doing something? Who chases it?

*Why we asked: Decides ticket state and follow-up after an approval request.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 29. To Rosa Mendes, head of customer operations

If the same customer sends two tickets about the same return (or the same request twice), what should the app do with the second one — process it again, link it, or just reply that one is already in progress?

*Why we asked: Prevents double refunds and wrong handling of duplicate tickets.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 30. To Rosa Mendes, head of customer operations

When an email matches several orders, or the items a customer names are not on the order they gave, what should the app do — ask which order, or hand it to a person?

*Why we asked: Decides how ambiguous order matching is resolved.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 31. To Rosa Mendes, head of customer operations

When we ask a customer for missing info (order number or reason), how long do we wait before chasing, and how long before closing the ticket as waiting_on_customer with no reply?

*Why we asked: Sets the chase and auto-close timers in the app.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 32. To Rosa Mendes, head of customer operations

For an exchange: who pays any price difference between the returned item and the new size, colour or item? And can final-sale items be exchanged under R2's day 31–60 window, or only refunded-credit excluded entirely?

*Why we asked: Decides exchange computation and final-sale handling in exchanges.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 33. To Tomás Reyes, finance lead

The $8 label fee (R5/R6) is deducted once per return. Deducted from what exactly — the refund amount, the store credit amount, or charged separately to the customer's payment method? And confirm it is never taken when the return is our error (wrong item, damaged, defective).

*Why we asked: Decides refund math in every non-our-error return.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them. Refunds go to the original payment method.

## 34. To Tomás Reyes, finance lead

For a refund or credit over $250 waiting in #refund-approvals: if the approval is denied, what should the app do with the ticket and tell the customer? If no decision arrives, how long should the app wait and what happens then?

*Why we asked: Sets the app's behavior after an approval.decided denial or timeout.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 35. To Ivy Chen, support team lead

If the same customer sends two tickets for the same return request, what should the app do with the second one — process it again, link it to the first, or reply that it's already in progress? Does a duplicate refund ever risk being issued twice?

*Why we asked: Prevents double refunds on repeated requests.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 36. To Ivy Chen, support team lead

When an email matches several orders, or the items a customer names are not on the order number they gave, what should the app do — ask the customer which order or which items, or hand the ticket to a person?

*Why we asked: Decides branching in order lookup and mismatch cases.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 37. To Ivy Chen, support team lead

When a return falls outside policy and none of the rules give an outcome — e.g. a used item after day 60 with no defect, or a final-sale item — does the app decline outright in a reply, or hand the ticket to a person?

*Why we asked: Determines outcome for out-of-policy requests.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R4: final-sale items cannot be returned unless defective. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 38. To Tomás Reyes, finance lead

For an exchange under R2 (day 31–60): who pays any price difference between the returned item and the new size, colour or item? And does the 30-day full-refund window (R1) also allow an exchange, or is exchange only offered in the 31–60 window?

*Why we asked: Decides exchange offer conditions and any extra charge.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 39. To Sam Okoro, IT

What scheduled jobs or timers should the app run besides answering tickets — e.g. auto-closing a waiting_on_customer ticket after how many days, chasing a customer for missing info after how long, expiring an approval request after how long?

*Why we asked: Defines the timed behaviors the app must implement.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 40. To Ivy Chen, support team lead

Replies to customers: what must every reply contain — the policy rule name like 'R1' or a plain-language policy line? What tone, and how is each reply signed — a team name, 'Halden Trail Support', or a person's name?

*Why we asked: Shapes every customer-facing message the app sends.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 41. To Rosa Mendes, head of customer operations

For an exchange under R2 (day 31-60), who pays any price difference between the returned item and the new size, colour or item: the customer pays the difference, we absorb it, or it is only allowed for same-price exchanges?

*Why we asked: The payments_exchange call needs to know whether a price difference is charged or the exchange is refused.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 42. To Rosa Mendes, head of customer operations

If the same customer sends a second ticket about a return already in progress, should the app process it again, reply that one is already in progress, or link it to the first and do nothing? I want to be sure no duplicate refund is issued.

*Why we asked: Duplicate requests could otherwise trigger a second refund or credit.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 43. To Rosa Mendes, head of customer operations

For a refund over $250 waiting for approval in #refund-approvals: if the approval is denied, what should the app tell the customer and do with the ticket? If no decision arrives, how many days should the app wait before doing something, and what then?

*Why we asked: The app must handle approval.decided with a denied outcome, and a timeout.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 44. To Rosa Mendes, head of customer operations

When we set a ticket to waiting_on_customer after asking for missing info, how many days do we wait before chasing the customer, and how many days before closing the ticket? Is the ticket then solved, and does anything else happen?

*Why we asked: A scheduled job and auto-close rule depend on these numbers.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 45. To Rosa Mendes, head of customer operations

When a return falls outside every rule — e.g. a used item after day 60 with no defect, or a final-sale item returned within 30 days unused — should the app reply declining the return, offer store credit, or hand the ticket to a person? Pick one for each of my two examples.

*Why we asked: The app needs an outcome for requests no rule covers.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 46. To Rosa Mendes, head of customer operations

The $8 label fee taken once per return (not when the return is our error): is it deducted from the refund amount, deducted from the store credit amount, or charged separately to the customer's payment method?

*Why we asked: The refund/credit calculation depends on where the $8 comes from.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 47. To Sam Okoro, IT

You said put an idempotency key on every money call and retry helpdesk 503s. If a payments refund or exchange keeps failing after retries, what should the app do: post to a teamchat channel (which one?), add a helpdesk note, or leave the ticket open and untouched?

*Why we asked: The app needs a failure path for payment calls, not just helpdesk.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 48. To Sam Okoro, IT

Besides chasing missing info: should the app run any timed job that expires an approval request after a certain number of days, and if so how many days before it re-asks or escalates in #refund-approvals?

*Why we asked: Approval timeout handling is a scheduled event the app must implement.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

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

When a refund or credit over $250 is denied in #refund-approvals, should the app hand the ticket to a person or reply to the customer directly?

*Why we asked: our default M18: If an approval request in #refund-approvals is denied, do not issue the refund or credit, add an internal note recording the denial, and hand the ticket to a person (with_person) with*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 54. To Ivy Chen, support team lead

When an email matches multiple orders or the item named is not on the given order, should the app ask the customer to clarify or hand the ticket to a person?

*Why we asked: our default M19: If a customer's email matches multiple orders or the item they describe does not match the order number they gave, ask the customer to clarify which order or item they mean, set the t*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 55. To Sam Okoro, IT

If a payments or helpdesk call still fails after retries, should the app hand the ticket to a person with an internal note, or also post an alert to a team chat channel?

*Why we asked: our default M20: If a payments or helpdesk call continues to fail after retries, do not promise a refund or credit to the customer, add an internal note with the failure details if possible, and hand *

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.
