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

For a return on day 31 to 60, the policy says the customer gets store credit or an exchange. Does the app pick one, or does the customer choose? If the customer chooses, what does the app do while it waits for their answer?

*Why we asked: Decides whether the app acts at once or asks, and what it does in the gap.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Rosa Mendes, head of customer operations

For a defective item covered under R3, the policy says offer a replacement first, then refund if it is out of stock or declined. Who decides the customer's answer is a decline, and how long does the app wait before treating no answer as a decline?

*Why we asked: Sets the wait time and the path from replacement to refund.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Tomás Reyes, finance lead

The $8 label fee is deducted once per return. Is it deducted from a refund, from credit, from both, or charged separately? If a refund is $5 or the customer takes an exchange, is the $8 still taken?

*Why we asked: The app must compute the final amount and cannot guess which pool the $8 comes from.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 9. To Rosa Mendes, head of customer operations

R7 gives a 15% deduction when an item comes back without parts it was sold with. For a kit sold as several parts, is the 15% taken on the whole kit price or only on the missing part, and does R12 (part refund at kit price × part list price ÷ sum of list prices) apply instead when they keep the rest?

*Why we asked: Two rules touch kits; the app needs to know which one wins and on what base.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 10. To Tomás Reyes, finance lead

For a refund above $250, the request goes to #refund-approvals. What happens to the ticket while approval is pending: does the app tell the customer it is waiting, and if approval never comes or is denied, what outcome does the customer get?

*Why we asked: The app must set a status and a reply for the pending and denied cases.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 11. To Ivy Chen, support team lead

R9 says a return needs an order number or a matching email, and otherwise we ask the customer. If the customer never replies with either, or the order they name is not found in the payments service, what does the app do with the ticket?

*Why we asked: Sets the no-response path and the not-found path, which the policy leaves open.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 12. To Tomás Reyes, finance lead

R6 caps a refund at what was paid less anything already refunded on that item. If a customer asks for a refund on a line that was already fully refunded, or asks for credit after a partial refund, does the app refuse, give the remainder, or go to a person?

*Why we asked: The app needs the rule for a request that arrives on top of a prior payout.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 13. To Ivy Chen, support team lead

R8 says a gift recipient gets store credit only. How does the app know the requester is a gift recipient: is it the gift flag on the order, the email not matching the buyer, or something else? And if the buyer themselves asks on a gift order, do they get a normal refund?

*Why we asked: The gift flag on the order may not say who is writing in; the app must know who the rule applies to.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R8: a gift recipient gets store credit only. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 14. To Sam Okoro, IT

The practice copy of the help desk, payments, team chat, and policy services: what records does it hold that we can test with? Please give the ticket ids, order ids, customer ids, and any approval requests, by their ids, and say what each one is meant to try out (for example: a late return, a gift order, an over-$250 refund).

*Why we asked: Without known practice records we cannot safely try the app before it meets real customers.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Test mode only. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 15. To Sam Okoro, IT

You said the help desk sometimes returns 503 and we should retry. How many times and how long should the app wait between retries? And what should it do when other services fail the same way — payments_refund, payments_label, teamchat_request_approval — or when the help desk keeps failing after retries: leave the ticket untouched, set a status, tell the customer, or hand it to a person?

*Why we asked: The app acts on live requests; we must know what to do when each service fails, or it may refund partially or double-handle a ticket.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 16. To Sam Okoro, IT

Which events besides a customer's message will reach this app, and when? For example: the approval.decided event after teamchat_request_approval, a customer reply on an open ticket, or scheduled jobs (such as closing tickets after no answer). For each one, what should the app do with it?

*Why we asked: The app must resume work when an approval decision or customer reply arrives later; if we don't know what events come, refunds will hang forever.*

> The practice copy of our services has sample tickets and orders in it, for example ticket T-E1 and order HT-101. Order HT-109 is a kit. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 17. To Ivy Chen, support team lead

Sometimes the same customer sends two tickets for the same order line, or the same event arrives twice. How should the app treat a second request for a refund that was already paid or already in progress: refuse it, merge the tickets, refund again, or hand it to a person? And does a second ticket on the same line count toward the 3-returns-in-90-days rule in R11?

*Why we asked: Without this, the app could refund twice or wrongly escalate a customer as a repeat returner.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 18. To Ivy Chen, support team lead

R3 covers an item defective in normal use, and R5 speaks of our error. The app cannot inspect the item, so: does it take the customer's word that an item is defective or damaged on arrival, or does it ask for photos, or hand it to a person? And "wrong item" — is that whatever the customer says arrived, or does someone check it against the order?

*Why we asked: Defects and our-error returns get free labels, shipping refunds and full refunds; the app must know what evidence it needs before granting them.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 19. To Rosa Mendes, head of customer operations

The 30-day limit is counted from delivery, day 0 to day 30 inclusive. What about the R3 defect window of 1 year from delivery: is day 365 inside and day 366 outside, the same way? And what date counts as "delivery" when the order shows only a ship date — the tracking delivery date, or something else?

*Why we asked: The app must compare dates exactly; a wrong edge or wrong start date sends refund requests to the wrong outcome.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 20. To Rosa Mendes, head of customer operations

When R11 says hand it to a person (injury or safety incident, legal threat, open payment dispute, more than 3 returns in 90 days): what exactly should the app do — set the ticket status to with_person, post the details to a team chat channel, add an internal note? And should it also reply to the customer, and if so, saying what?

*Why we asked: These are the cases your team must see; if the handover is silent, tickets will sit unowned.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 21. To Ivy Chen, support team lead

You said replies are plain and short, name the clause, and sign "Halden Trail Support". Besides that, is there anything every customer reply must contain — the order number, the refund amount in dollars, a deadline for the customer to act, an apology for our errors? And is there anything the app must never say, such as promising a refund before approval?

*Why we asked: The app writes to customers on its own; a message missing the amount or deadline creates tickets your team must fix.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 22. To Tomás Reyes, finance lead

For a return on day 31 to 60, the policy offers store credit or an exchange. Does the app pick one, or does the customer choose? If the customer chooses, what does the app do while it waits — set the ticket to waiting_on_customer?

*Why we asked: Decides what the app offers and the ticket status while waiting.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Tomás Reyes, finance lead

For a defective item under R3, the app offers a replacement first. How long does the app wait for the customer's answer before treating no answer as a decline and refunding in full?

*Why we asked: Sets the wait and the no-answer path for defect claims.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 24. To Tomás Reyes, finance lead

For a refund or credit above $250 waiting in #refund-approvals: should the app tell the customer it is waiting, and what does the customer get if approval is denied or never comes — a lesser outcome, store credit, or a person?

*Why we asked: Defines ticket behavior and outcome around pending and denied approvals.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 25. To Tomás Reyes, finance lead

The $8 label fee is deducted once per return. Is it deducted from a refund, from credit, from both, or charged separately? If the refund is under $8, or the customer takes an exchange, is the $8 still taken?

*Why we asked: Changes the exact refund and credit amounts the app sends.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 26. To Tomás Reyes, finance lead

R6 caps refunds at what was paid less anything already refunded. If a line was already fully refunded and the customer asks again, does the app refuse, give the remainder, or hand it to a person? And for credit after a partial refund, is credit capped at the remainder or refused?

*Why we asked: The app must know what to do on already-refunded lines.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 27. To Tomás Reyes, finance lead

R9: if the customer never replies with an order number or a matching email, or the order they name is not found in the payments service, what does the app do with the ticket — close it, leave it open, or set waiting_on_customer, and for how long?

*Why we asked: Sets the end state for unfindable orders.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Tomás Reyes, finance lead

R8: a gift recipient gets store credit only. How does the app know the requester is a gift recipient — the gift flag on the order, the email not matching the buyer, or something else? If the buyer themselves asks on a gift order, do they get a normal refund?

*Why we asked: Decides whether every request on a gift-flagged order gets credit only.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 29. To Tomás Reyes, finance lead

Final-sale items cannot be returned unless defective. How does the app know an item is final sale — a flag on the order line? Does the final-sale rule also block store credit and exchanges on day 31 to 60, or only refunds?

*Why we asked: Decides what the app can offer on final-sale lines.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 30. To Ivy Chen, support team lead

For an unused item returned on day 31 to 60, the policy gives store credit or an exchange. From your support work: does the app pick one of these, or does the customer choose? If the customer chooses, what does the app do while waiting — set the ticket to waiting_on_customer and hold everything?

*Why we asked: Decides whether the app can act at once or must pause the ticket.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 31. To Rosa Mendes, head of customer operations

When R11 applies (injury, safety incident, legal threat, open dispute, or more than 3 returns in 90 days), what exactly should the app do with the ticket? Please name each step: set status to with_person, add an internal note, post details to which team chat channel, and whether the customer gets a reply and what it should say.

*Why we asked: The app must know the exact hand-off steps so a person can pick it up.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 32. To Ivy Chen, support team lead

Two timing questions from tickets you handle: for the R3 defect window of 1 year from delivery, is day 365 inside and day 366 outside, like the 30-day rule? And when the order shows only a ship date, what date counts as delivery — the tracking delivery date, or something else?

*Why we asked: The app must compute both windows from a specific date.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 33. To Ivy Chen, support team lead

About the $8 label fee on tickets you handle: is it deducted from a refund, from store credit, from both, or charged separately? If the refund comes to less than $8, or the customer takes an exchange instead of a refund, is the $8 still taken?

*Why we asked: Determines the exact refund and credit amounts the app pays out.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 34. To Ivy Chen, support team lead

When a refund or credit over $250 is waiting for approval in #refund-approvals, what do you tell the customer in the meantime, and what does the ticket status become? If the approval is denied or never arrives, what does the customer get — a lesser outcome, store credit, or a person?

*Why we asked: The app must handle the pending and denied paths, not just the approved one.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 35. To Rosa Mendes, head of customer operations

The app cannot inspect items. For a customer claiming an item is defective or damaged on arrival, does the app take their word, ask for photos, or hand the ticket to a person? And for a claimed wrong item, does the app compare it against the order lines itself or does someone check?

*Why we asked: Decides whether defect and wrong-item tickets can close automatically or must stop.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 36. To Rosa Mendes, head of customer operations

When a second ticket arrives for the same order line with a refund already paid or in progress, what should the app do: refuse, merge, refund again, or hand to a person? And does a duplicate ticket on the same line count as a separate return toward the 3-returns-in-90-days rule in R11?

*Why we asked: Prevents double refunds and sets how the R11 count is computed.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 37. To Rosa Mendes, head of customer operations

R8 says a gift recipient gets store credit only. How should the app know the requester is a gift recipient: the gift flag on the order, the requester's email not matching the buyer, or something else? And if the buyer themselves asks on a gift order, do they get a normal refund?

*Why we asked: The app must apply R8 to the right people automatically.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 38. To Rosa Mendes, head of customer operations

R4 blocks returns of final-sale items unless defective. How does the app know an item is final sale — a flag on the order line in the payments service? And does the final-sale block also stop store credit and exchanges on day 31 to 60, or only cash refunds?

*Why we asked: Sets which outcomes are allowed for final-sale lines.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 39. To Ivy Chen, support team lead

From tickets you have handled: if a customer asks for a refund on a line that was already fully refunded, does the app refuse, give any remainder, or hand it to a person? And if they ask for store credit after a partial refund on the same line, is credit capped at the remainder or refused?

*Why we asked: R6 gives the cap but not what the app does when the remainder is zero.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective.

## 40. To Ivy Chen, support team lead

R9 says ask the customer when no order number or matching email is given. From your work: if the customer never replies, or the order they name is not found, what happens to the ticket — close it, leave it open, or set waiting_on_customer, and after how long?

*Why we asked: The app must know the end state for unanswerable tickets.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 41. To Sam Okoro, IT

For the 503s from the help desk: how many times should the app retry and how long between retries? If payments_refund, payments_label, or teamchat_request_approval fail the same way, or the help desk keeps failing after retries, should the app leave the ticket untouched, set a status, tell the customer, or hand it to a person?

*Why we asked: The app must fail safely on money and message calls.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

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

## 50. To Ivy Chen, support team lead

When an order number is not found or a customer never replies to an R9 request, how long should the ticket stay in waiting_on_customer before closing or handing off?

*Why we asked: our default M3: If the order number provided by the customer is not found in the payments service, ask the customer to check and resend a valid order number or matching email, keep the ticket in waiti*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action. Replies are plain and short, name the clause, and sign "Halden Trail Support".

## 51. To Rosa Mendes, head of customer operations

When handing a ticket to a person under R11, should the app also post to a team chat channel, and should the customer receive an automatic reply?

*Why we asked: our default M5: When handing a ticket to a person under R11, take no money or fulfillment action, set the ticket status to with_person, add an internal note recording the R11 reason, and send the cust*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 52. To Tomás Reyes, finance lead

For a non-error exchange or a refund under $8, should the $8 label fee be charged separately or waived?

*Why we asked: our default M11: For non-error returns, deduct the $8 label fee from the refund or store credit amount (floored at $0 so no negative payout occurs); when the customer chooses an exchange with no refun*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 53. To Rosa Mendes, head of customer operations

On a gift order, if the buyer themselves requests the return, do they get a normal refund to their original payment method?

*Why we asked: our default M16: Treat the requester as a gift recipient when the order's gift flag is true and the requester's email does not match the buyer's email, or when the customer states the item was a gift.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 54. To Tomás Reyes, finance lead

When an over-$250 approval in #refund-approvals is denied, should the ticket be handed to a person or should the app send a denial reply directly?

*Why we asked: our default M18: While an over-$250 refund or credit is waiting for approval in #refund-approvals, do not promise approval; send the customer a short reply citing R10 stating the request is under revi*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 55. To Sam Okoro, IT

How many retries and what backoff should the app use for 503 errors, and how should it alert the team if a service stays down?

*Why we asked: our default M21: Retry transient 503 errors with short backoff up to a few attempts; if a call still fails after retries, do not issue duplicate money calls and leave the ticket untouched or for a per*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.

## 56. To Rosa Mendes, head of customer operations

What do you do first in this case: Wrong item sent (our error)? And what if that is not possible?

*Why we asked: nobody said it: Hand the ticket to a person without moving money or issuing a label, noting that R5 makes the label free and refunds original shipping.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 57. To Rosa Mendes, head of customer operations

What do you do first in this case: Damaged on arrival (our error)? And what if that is not possible?

*Why we asked: nobody said it: Hand the ticket to a person without moving money or issuing a label, noting that R5 makes the label free and refunds original shipping.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 58. To Rosa Mendes, head of customer operations

For the R3 1-year defect window, is day 365 from delivery (day 0) inside and day 366 outside?

*Why we asked: our default M5: Count the 1-year defect window from delivery day 0, with day 365 inside and day 366 outside.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 59. To Rosa Mendes, head of customer operations

For a wrong item or damaged-on-arrival return, should the app replace first like R3, refund in full, or let the customer choose?

*Why we asked: our default M8: For wrong item or damaged on arrival claims, hand the ticket to a person without moving money, noting that R5 makes the label free and refunds original shipping.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 60. To Tomás Reyes, finance lead

For a non-error exchange or a refund under $8, should the $8 label fee be charged separately, waived, or handled by a person?

*Why we asked: our default M9: If a non-error return is an exchange or has a refund or credit amount under $8, hand the ticket to a person rather than issuing a negative amount or charging separately.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 61. To Rosa Mendes, head of customer operations

On a gift order, should the app use the order's gift flag, and if the buyer themselves asks for a return, do they get a normal refund?

*Why we asked: our default M13: Treat an order with the gift flag set as a gift return; if the buyer themselves requests a cash refund on a gift order, hand the ticket to a person.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.
