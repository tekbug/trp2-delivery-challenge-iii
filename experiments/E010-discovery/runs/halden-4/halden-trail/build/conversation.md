# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. To Rosa Mendes, head of customer operations

What is the time limit for a customer to request a return, counted from what date (delivery date or order date), and does anything happen if they are past it — automatic refusal, or always a person?

*Why we asked: Decides whether the app can refund automatically or must refuse/escalate; the counted-from date changes which tickets qualify.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 2. To Tomás Reyes, finance lead

What is the approval limit in money for refunds, and is it counted per line, per order, or per ticket? What exactly happens when a refund is at the limit itself?

*Why we asked: The app must decide when to call teamchat_request_approval; the unit of the limit changes many decisions.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 3. To Rosa Mendes, head of customer operations

When a refund is given, who pays the original shipping fee — is it refunded, kept, or does it depend on the reason? What about return label costs: when is the label free and when does the customer pay?

*Why we asked: payments_refund can optionally refund shipping and payments_label can be free or charged; the app needs the rule.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 4. To Tomás Reyes, finance lead

When one line of an order was already refunded or exchanged before, what should the app do if the customer asks again for that same line — refuse, allow, or pass to a person?

*Why we asked: Avoids double refunds; the app must know whether prior refunds block new ones and how to detect them.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 5. To Rosa Mendes, head of customer operations

What kinds of return reasons lead to which outcome — for example, does a faulty item get a refund while a change-of-mind gets credit or exchange? What decides between refund, credit, and exchange?

*Why we asked: The core decision table of the app; every request maps a reason to an action.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Rosa Mendes, head of customer operations

Are there goods that can never be returned or exchanged (final sale, underwear, food, used gear), and are there customers treated differently, e.g. by return history or VIP status?

*Why we asked: helpdesk_customer_returns and order lines exist; the app needs exclusions and customer-specific rules to avoid policy-breaking refunds.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Tomás Reyes, finance lead

When a customer asks to return only part of a line or some lines of a multi-line order, is a partial-line refund allowed, and how is the amount worked out?

*Why we asked: payments_refund can refund part of a line; the app must know the rule for partial amounts.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 8. To Rosa Mendes, head of customer operations

What kinds of tickets must always go to a person, no matter the amount — for example legal threats, disputes, chargebacks, or requests from a gift recipient?

*Why we asked: The app must never auto-close these; success metric counts tickets closed without the team, so the exclusion list matters.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 9. To Ivy Chen, support team lead

What does a good reply to a customer look like — what tone, what must every message contain (policy reference, next steps, refund amount), and how is it signed? Does every decision message need to cite the policy part it rests on?

*Why we asked: The app writes replies to customers; every message's tone, content and policy citation depends on this.*

> Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 10. To Ivy Chen, support team lead

When a customer's return request is missing information — no order number, no item, or the order can't be found by their email — what should the app do: ask the customer, set the ticket to waiting_on_customer, or hand it to a person? And if they never reply?

*Why we asked: The app must decide whether to ask the customer, note it, or escalate when the request or order is missing.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 11. To Ivy Chen, support team lead

What should the app do when the same return request arrives twice, or the same ticket gets two messages — should it check for an earlier refund on the same lines before acting, and what does it do if it finds one already in progress?

*Why we asked: Double refunds on duplicate requests would break the zero-policy-violation goal.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 12. To Sam Okoro, IT

When one of the services fails — the payments system won't return the order, or helpdesk_reply fails — what should the app do: retry, hand the ticket to a person, or wait? Which failures should go to a channel in team chat?

*Why we asked: The app runs live on its own; it needs a rule for each service failure.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 13. To Sam Okoro, IT

Besides customer messages, what other events will the app receive — approval decisions arriving later, scheduled jobs, status changes — and what should it do with each? What happens when an approval decision never arrives?

*Why we asked: The approval flow depends on a later delivery; the app must know what to do while waiting and on timeout.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 14. To Ivy Chen, support team lead

Rosa mentioned items that are faulty, damaged, or not what was ordered. What exactly counts as not-as-promised in your returns policy, and does a faulty item always get a free label and a full refund, including shipping? What happens with an item that arrives damaged by the customer's own use?

*Why we asked: This decides between refund, credit and exchange outcomes and whether shipping/label costs are covered.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 15. To Ivy Chen, support team lead

Are any customers treated differently — gift recipients asking for a return when someone else paid, VIP customers, or customers the order says something special about? Who is the refund paid to when the order was a gift?

*Why we asked: The order data has a gift flag; the app needs to know if that changes the outcome or who gets the money.*

> R8: a gift recipient gets store credit only.

## 16. To Rosa Mendes, head of customer operations

Tomás cites rules R6 and R10, and you cited R11 — but our notes list R1 to R9 and none of us has seen R1, R2, R3, R4, R5, R7, R8 or R9. Where do we find the full written policy, or can you tell me what those rules say?

*Why we asked: Every decision must cite a policy part; the app cannot act correctly without the full rule set.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 17. To Tomás Reyes, finance lead

When a refund goes to #refund-approvals for approval, what should the app do with the ticket while it waits — set it to waiting_on_customer, with_person, or leave it open? Is the customer told anything at that point? And if the approval decision never arrives, how long should the app wait and what does it do then?

*Why we asked: The app must hold the ticket, message the customer, and have a fallback when approval.decided never comes.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 18. To Tomás Reyes, finance lead

Who is allowed to approve in #refund-approvals — anyone in the channel, or a specific person or role? Does the app need to check who decided, or is any approval.decided delivery final? And should the amount being approved be the line refund only, or include the shipping fee and any earlier partial refund?

*Why we asked: Deciding whether a decision is valid and what number the app sends for approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 19. To Tomás Reyes, finance lead

Rosa and Ivy could not tell me the return time window. What is the limit for a customer to request a return, counted from which date (delivery or order date), and is a request past the limit refused automatically, offered something smaller like credit, or handed to a person?

*Why we asked: Every ticket's first check depends on the window and its start date.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 20. To Tomás Reyes, finance lead

When an item is returned, is the original shipping fee refunded, kept by Halden Trail, or does it depend on the reason (faulty vs change of mind)? And when is a return label free versus at the customer's cost?

*Why we asked: The refund amount the app sends to payments_refund, and the label choice, depend on this.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return. Refunds go to the original payment method.

## 21. To Ivy Chen, support team lead

What decides between a refund, store credit, and an exchange for each return reason — specifically: change of mind, wrong size, item faulty, and wrong item shipped. Does each reason lead to exactly one outcome, or does the customer choose from a set the policy allows?

*Why we asked: This is the core decision the app makes on every routine ticket.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 22. To Ivy Chen, support team lead

Are there goods that can never be refunded or exchanged — final sale, underwear or hygiene items, food, or used gear — and how does the app recognise them on an order line?

*Why we asked: The app must refuse or escalate certain items automatically.*

> R4: final-sale items cannot be returned unless defective.

## 23. To Ivy Chen, support team lead

Tomás and Rosa cite rules R1 to R12, but nobody has told me what R1, R2, R4, R5 and R7 say. Can you tell me, rule by rule, what each of those five covers?

*Why we asked: These are cited policy rules the app must apply and reference in every decision.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R4: final-sale items cannot be returned unless defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 24. To Sam Okoro, IT

When the same return request arrives twice, or a ticket gets two messages about the same lines while a refund is already in progress, what should the app do — ignore the second, check for the earlier refund first, or hand it to a person?

*Why we asked: Ivy could not answer this; duplicate requests could cause double refunds.*

> Put an idempotency key on every money call. Approval decisions can arrive twice.

## 25. To Sam Okoro, IT

You said to put an idempotency key on every money call. Say a customer sends a second message on the same ticket asking to return the same line while a refund is already in progress. Should the app tell the customer 'we're already on it' and do nothing, re-check the earlier refund and refuse the second, or hand the ticket to a person?

*Why we asked: 400 tickets a week means duplicate requests will happen; the app needs a fixed behavior.*

> Put an idempotency key on every money call. Approval decisions can arrive twice.

## 26. To Sam Okoro, IT

If an approval request goes to #refund-approvals but no approval.decided delivery ever comes back, how long should the app wait, and what should it do then — hand the ticket to a person, close it, or keep waiting?

*Why we asked: A refund over $250 would hang forever without a timeout rule.*

> Test mode only. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 27. To Tomás Reyes, finance lead

When a refund goes to #refund-approvals: who is allowed to approve — anyone in the channel or a named person — and is any approval.decided delivery final, or must the app check who decided? What amount is being approved: the line refund only, or line refund plus shipping fee refund and any deductions?

*Why we asked: The app must decide whether to trust a delivery blindly and what number to send for approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 28. To Tomás Reyes, finance lead

While a refund waits for approval in #refund-approvals, what should happen to the helpdesk ticket — set it to with_person, waiting_on_customer, or leave it open — and should the customer be told anything at that moment, or only after the decision comes back?

*Why we asked: Decides ticket state and message flow for every over-limit refund.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 29. To Tomás Reyes, finance lead

Refund amounts can come out fractional: the kit-part formula (kit price × list price ÷ sum of list prices), the 15% missing-parts deduction, and the $8 label fee. How are amounts rounded — to the cent, up, down, nearest — and is the $8 label fee deducted before or after the 15% deduction when both apply?

*Why we asked: Two rules can combine; the exact refunded amount must not be guessed.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 30. To Ivy Chen, support team lead

R2 says day 31-60 gets 'store credit or an exchange'. Who picks which — does the app offer the customer the choice, or does the app decide (and by what)? And if the customer asks for a refund in that window, does the app offer credit/exchange instead, or hand it to a person?

*Why we asked: The app must know whether it chooses, offers, or escalates in the credit window.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 31. To Ivy Chen, support team lead

When a customer asks for a replacement (R3) or an exchange (R2) and the replacement item is out of stock, payments_replacement says nothing is sent. What should the app do then — refund automatically, offer credit, or ask the customer what they prefer? Same question for a size the customer wants that isn't available.

*Why we asked: Out-of-stock is a common case; the fallback outcome must be defined.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 32. To Sam Okoro, IT

You said retry the help desk's 503s. How long or how many times should the app retry before giving up, and what does it do with the ticket if replies keep failing — leave it open, or flag it to a team chat channel? Which channels besides #refund-approvals can the app post to?

*Why we asked: Retry limits and failure escalation decide whether tickets get stuck silently.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 33. To Sam Okoro, IT

You said the approval-timeout question was test mode only. I need to be sure what that means. Two readings I can see: (a) in production there is no timeout, the app waits for approval.decided forever; (b) the timeout idea only existed in a test, and in production a missing decision should be raised to a person. Which is it, and if a decision truly never arrives in production, what should the app do with the ticket?

*Why we asked: The app must know what to do when an approval never comes back, or tickets hang forever.*

> Test mode only. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 34. To Tomás Reyes, finance lead

When a second message arrives on the same ticket asking to return a line while a refund for that line is already in progress, does R6 mean the app should tell the customer the refund is already being processed and take no other action, or refuse the second request, or hand the ticket to a person?

*Why we asked: About 400 tickets a week will include duplicates; the app must know whether to re-check R6 and what to tell the customer.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 35. To Rosa Mendes, head of customer operations

While a refund waits for approval in #refund-approvals, what should happen to the helpdesk ticket: set to with_person, waiting_on_customer, or left open? And should the customer be told anything at that moment, or only after the decision comes back?

*Why we asked: The app sets ticket status and writes replies; it must know the state of the ticket during the wait.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 36. To Rosa Mendes, head of customer operations

Who is allowed to approve in #refund-approvals: anyone in the channel, or a named person or role? And is any approval.decided delivery final, or must the app check who made the decision? Also, is the amount being approved the line refund only, or the line refund plus the shipping-fee refund and after the deductions?

*Why we asked: The app decides whether to act on a decision and what number goes into the approval request.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 37. To Ivy Chen, support team lead

Refund amounts can come out fractional: the kit-part formula (R12), the 15% missing-parts deduction (R7), and the $8 label fee. How is a final amount rounded — to the nearest cent, up, or down? And when both the 15% deduction and the $8 label fee apply, is the $8 taken before or after the 15%?

*Why we asked: Every refund the app issues must produce an exact amount; order of operations changes it.*

> R4: final-sale items cannot be returned unless defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 38. To Tomás Reyes, finance lead

Under R2 (day 31-60, store credit or an exchange): if the customer in that window asks for a refund, should the app reply offering only credit or exchange, or hand the ticket to a person? And who picks between credit and exchange — does the app offer the customer the choice, or decide itself?

*Why we asked: The app must know what outcome to produce for a refund request in the 31-60 day window.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 39. To Sam Okoro, IT

R4 says final-sale items cannot be returned unless defective. How does the app recognise a final-sale item on an order line from payments_get_order — is there a flag, a SKU pattern, or something else it can read?

*Why we asked: The app must apply R4 automatically, so it needs a machine-readable signal on the line.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 40. To Sam Okoro, IT

You said retry the help desk's 503s. For how long or how many attempts should the app retry before giving up? And when a reply or an order lookup keeps failing, what should happen to the ticket, and which team chat channel should the app post the failure to besides #refund-approvals?

*Why we asked: The app needs a retry limit and a failure route so tickets are not lost when services fail.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 41. To Tomás Reyes, finance lead

When both the 15% missing-parts deduction (R7) and the $8 label fee apply to one refund, is the $8 taken before or after the 15% is calculated? And should the final amount be rounded to the nearest cent, up, or down? Please give the exact order and rounding rule.

*Why we asked: The app must compute refund amounts deterministically; order of deduction and rounding change the amount paid.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 42. To Tomás Reyes, finance lead

While a refund waits for a decision in #refund-approvals, what should happen to the helpdesk ticket: set to with_person, waiting_on_customer, or left open? Should the customer be told anything at that moment, or only after the decision comes back?

*Why we asked: The app must set a ticket status and decide on customer communication when it requests approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 43. To Tomás Reyes, finance lead

In #refund-approvals, who is allowed to approve: anyone in the channel, or a named person or role? Is any approval.decided delivery final, or must the app check who decided? And is the approved amount the line refund only, or line refund plus shipping-fee refund after deductions?

*Why we asked: Deciding whether the app can auto-execute an approval depends on who may approve and what amount is checked against the $250 limit.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 44. To Tomás Reyes, finance lead

When a second message arrives on the same ticket asking to return a line while a refund for that line is already in progress, should the app tell the customer the refund is already being processed and do nothing, refuse the second request, or hand the ticket to a person?

*Why we asked: The app must know what to do when a duplicate return request arrives mid-refund to avoid double refunds.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 45. To Ivy Chen, support team lead

Under R2 (day 31–60), the outcome is store credit or an exchange. If the customer in that window asks for a refund, should the app offer only credit or exchange, or hand the ticket to a person? And who picks between credit and exchange: does the app offer the customer the choice, or decide itself?

*Why we asked: The app must know which outcome to produce in the day 31–60 window and who chooses.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 46. To Ivy Chen, support team lead

When a customer's return request is missing the order number or the email does not match any order, and the app asks the customer and waits: what happens if the customer never replies? After how long should the ticket be solved, kept waiting, or handed to a person?

*Why we asked: The app must know the follow-up and timeout behavior for waiting_on_customer tickets.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 47. To Sam Okoro, IT

On a payments_get_order line, how can the app tell a final-sale item (R4) apart from a normal one: is there a flag, a SKU pattern, or something else it can read? Same question for the delivery date the 30-day window is counted from.

*Why we asked: The app cannot apply R4 or R1/R2 windows without a machine-readable way to identify final-sale lines and delivery date.*

> Test mode only.

## 48. To Sam Okoro, IT

You said retry the help desk's 503s. How many attempts or how long should the app retry before giving up? When a reply or order lookup keeps failing, what should happen to the ticket, and which team chat channel should the app post the failure to besides #refund-approvals?

*Why we asked: The app needs a retry limit and failure escalation path so failing calls don't silently drop tickets.*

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

## 53. To Tomás Reyes, finance lead

While a refund waits for approval in #refund-approvals, should the ticket be set to with_person without messaging the customer, and should a denied approval be handed to a person?

*Why we asked: our default M19: While a refund or credit is waiting for approval in #refund-approvals, set the ticket status to with_person, do not move money or promise approval to the customer, and only complete t*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 54. To Tomás Reyes, finance lead

When both the 15% missing-parts deduction (R7) and the $8 label fee (R5) apply, should the 15% be taken off the item first and the $8 deducted once from the total, and should fractional cents be rounded down or to the nearest cent?

*Why we asked: our default M20: When multiple calculations apply to a return (R12 kit-part proportion, R7 15% missing-parts deduction, and R5 $8 label fee), compute each item's eligible amount first (applying R12 an*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 55. To Ivy Chen, support team lead

Under R2 (day 31 to 60), if the customer asks for a refund or does not choose between store credit and an exchange, should the app ask them to choose and set the ticket to waiting_on_customer?

*Why we asked: our default M21: When a customer is eligible for store credit or an exchange under R2 (day 31 to day 60) and has not stated which they want (or asked for a refund), reply citing R2 to offer store cred*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 56. To Sam Okoro, IT

How many times should the app retry a helpdesk 503 or other service failure before handing the ticket to a person, and should persistent failures be posted to a specific team chat channel?

*Why we asked: our default M22: If a helpdesk 503 error or another service error persists after retries, stop retrying, move no money, add an internal note if possible, and hand the ticket to a person.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.
