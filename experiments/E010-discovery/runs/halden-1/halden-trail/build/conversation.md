# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. To Rosa Mendes, head of customer operations

What is the standard return window in days, is the last day included, what date is it counted from, and what happens if a request arrives after the window?

*Why we asked: Determines eligibility date math and late-return outcomes.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 2. To Rosa Mendes, head of customer operations

What are the different reasons customers ask for returns (such as change of mind, faulty or damaged gear, wrong item sent, or exchange), and what outcome does policy allow for each?

*Why we asked: Maps each request type to refund, credit, exchange, replacement, or escalation.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 3. To Rosa Mendes, head of customer operations

Which items or orders have special rules or are excluded from returns—for example, climbing or safety gear, clearance or final-sale items, used items, or bundles?

*Why we asked: Defines item-level exclusions and special handling rules.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 4. To Rosa Mendes, head of customer operations

What is the policy for gift orders (when the gift flag is set)—what outcomes are allowed, and who receives any refund or store credit?

*Why we asked: Controls how gift orders are processed instead of standard refunds.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 5. To Tomás Reyes, finance lead

What is the exact refund approval limit, is a refund equal to that limit included or excluded, and does it apply per request, per line, or per order?

*Why we asked: Sets the exact threshold for calling teamchat_request_approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 6. To Tomás Reyes, finance lead

When should the original shipping fee be refunded, and when should a return label be free versus at the customer's cost?

*Why we asked: Controls shipping fee refunds and free vs paid return labels.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. Refunds go to the original payment method.

## 7. To Tomás Reyes, finance lead

What should the app do if an order has an open payment dispute?

*Why we asked: Prevents double refunds or policy breaches on disputed orders.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Ivy Chen, support team lead

What is the limit on how many returns a customer can make in a given number of days, and what should the app do when a customer reaches or exceeds it?

*Why we asked: Defines how to use helpdesk_customer_returns and handle frequent returners.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 9. To Ivy Chen, support team lead

Besides high-value approvals and frequent returners, what kinds of tickets must always be passed to a person (status with_person)?

*Why we asked: Defines mandatory human escalation triggers.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Ivy Chen, support team lead

What must every customer reply include—such as tone, policy section references, and sign-off—and what should the app write in internal notes?

*Why we asked: Sets formatting, tone, policy citations, and audit notes.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 11. To Sam Okoro, IT

What events trigger the app (for example, new tickets, customer replies, approval decisions, or scheduled jobs), and how should it handle duplicate deliveries of the same event?

*Why we asked: Defines entry points and idempotency requirements.*

> Test mode only. Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 12. To Sam Okoro, IT

What should the app do if one of the services (helpdesk, payments, or teamchat) returns an error or times out?

*Why we asked: Defines error handling, retries, and fallback behaviour.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 13. To Ivy Chen, support team lead

What happens when a customer asks to return an unused item after day 30 from delivery—is there a window for store credit or exchanges, or is it declined?

*Why we asked: Determines post-30-day return outcomes and cutoff rules.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 14. To Ivy Chen, support team lead

What are the rules when an item is defective, damaged on arrival, or the wrong item was sent—including the time window, whether to send a replacement or refund, and what to do if the replacement is out of stock?

*Why we asked: Determines handling of faulty/wrong items and out-of-stock replacements.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 15. To Ivy Chen, support team lead

What is the policy for exchanges (different size, colour, or item)—what is the time window, and does the $8 return label fee apply?

*Why we asked: Determines when payments_exchange is allowed and label fee rules.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 16. To Ivy Chen, support team lead

What is the policy for gift orders (when the gift flag is set)—are refunds, store credit, or exchanges allowed, and who receives them?

*Why we asked: Determines how the app handles orders with the gift flag set.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R8: a gift recipient gets store credit only. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 17. To Ivy Chen, support team lead

Which items are excluded from returns or have special rules—such as used items, final-sale or clearance items, or climbing and safety gear?

*Why we asked: Determines non-returnable items and special product rules.*

> R4: final-sale items cannot be returned unless defective.

## 18. To Ivy Chen, support team lead

What should the app do when a customer's ticket is missing details (like the order number, item, or reason), or when the order cannot be found or does not match the customer's email?

*Why we asked: Determines when to set waiting_on_customer, look up orders by email, or escalate.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 19. To Tomás Reyes, finance lead

How is the $8 return label fee handled if the customer chooses store credit or an exchange, or if the item price is less than $8?

*Why we asked: Determines exact deduction and label fee calculation across outcomes.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 20. To Tomás Reyes, finance lead

What should the app do if a line or order has already been partially or fully refunded, credited, or exchanged?

*Why we asked: Prevents double refunds and defines partial-return handling.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 21. To Tomás Reyes, finance lead

Since store credit is not checked against what was paid, how should the app calculate the credit amount, including for discounted items or bundles?

*Why we asked: Ensures accurate payments_credit amounts without over-crediting.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 22. To Rosa Mendes, head of customer operations

When a ticket is escalated to a person (status with_person), should the app send a reply to the customer, add an internal note, or post to a teamchat channel?

*Why we asked: Defines exact actions required when escalating a ticket.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 23. To Rosa Mendes, head of customer operations

After an approval is requested in #refund-approvals, what should the app do when it is approved versus rejected, and is there a timeout if no one decides?

*Why we asked: Defines the workflow for approval.decided outcomes and unanswered requests.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 24. To Sam Okoro, IT

What events trigger the app (such as new tickets, customer replies, or scheduled jobs), and how should it handle a duplicate ticket or a 503 error retry limit?

*Why we asked: Defines event triggers, deduplication, and retry failure behavior.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 25. To Ivy Chen, support team lead

We have policy clauses R1 through R6 and R8 through R12—what does clause R7 say?

*Why we asked: Ensure no policy rule is missed in the decision logic.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 26. To Tomás Reyes, finance lead

We have policy clauses R1 through R6 and R8 through R12—what does clause R7 say?

*Why we asked: Ensure no financial policy rule is missed.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 27. To Rosa Mendes, head of customer operations

Are there any policy clauses beyond R12, or anything in R7 that we haven't covered yet?

*Why we asked: Confirm the complete list of policy clauses.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Ivy Chen, support team lead

What happens if an item is used or worn and not defective—is it declined, or is there a partial refund or restocking fee?

*Why we asked: Determine how to handle used non-defective returns.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 29. To Tomás Reyes, finance lead

For R10 (approvals above $250), is the $250 threshold checked against the net refund/credit amount after deducting the $8 label fee or adding refunded shipping?

*Why we asked: Correctly trigger approval requests near the $250 boundary.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 30. To Tomás Reyes, finance lead

When an approval request in #refund-approvals is rejected, what should the app do with the ticket?

*Why we asked: Handle rejected approval.decided events properly.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 31. To Tomás Reyes, finance lead

For R12 (kit part refund = kit price × part list price ÷ sum of kit list prices), how should fractional cents be rounded?

*Why we asked: Ensure exact cent calculation for kit part refunds.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 32. To Ivy Chen, support team lead

For R3 (defective items covered for 1 year from delivery), is day 365 inside and day 366 outside, and what window applies to wrong item or damaged on arrival?

*Why we asked: Set exact date boundaries for defective, wrong, and damaged items.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 33. To Rosa Mendes, head of customer operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 34. To Tomás Reyes, finance lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 35. To Ivy Chen, support team lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 36. To Sam Okoro, IT

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 37. To Tomás Reyes, finance lead

For R12 kit part refunds, should fractional cents be rounded down to the nearest cent or rounded to the nearest cent?

*Why we asked: our default M13: When calculating a kit part refund under R12 results in fractional cents, round down to the nearest cent so the total never exceeds what was paid.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 38. To Rosa Mendes, head of customer operations

When a ticket is handed to a person (status with_person), should the app send a holding reply to the customer or only add an internal note?

*Why we asked: our default M14: When a ticket is handed to a person (status with_person), add an internal note stating the reason and the policy clause, do not issue any refund, credit, replacement, or exchange, and*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 39. To Rosa Mendes, head of customer operations

When an approval request in #refund-approvals is rejected, should the app hand the ticket to a person or reply to the customer directly?

*Why we asked: our default M15: If an approval request in #refund-approvals is rejected, do not issue the refund or credit, add an internal note recording the rejection, and set the ticket status to with_person.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.
