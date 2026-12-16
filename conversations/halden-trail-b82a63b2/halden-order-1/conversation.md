# What Halden Trail's people told us

The request:

> We sell outdoor gear online and get about 400 return and refund requests a week. We want software that reads each request, checks the order, applies our returns policy, refunds or offers credit or an exchange, asks the customer when something is missing, and passes the odd ones to my team. Any refund over our approval limit needs one of us to approve it in our team chat first. Every decision should say which part of the policy it rests on. We measure success by how many routine tickets close without my team touching them, with zero refunds that break the policy.

## 1. Page policy_read returns

policy_read returns

*Why we asked: the client wrote it down*

> The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax.
> R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.
> R2 Late returns. Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless R3 applies.
> R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.
> R4 Final sale. Final-sale items cannot be returned unless defective.
> R5 Shipping. When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.
> R6 Cap. A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.
> R7 Incomplete returns. An item returned without parts it was sold with gets a 15% deduction on that item.
> R8 Gifts. A gift recipient gets store credit only.
> R9 Identification. A return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.
> R10 Approval. Any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.
> R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days.
> R12 Kits. A returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 2. To Rosa Mendes · Head of customer operations, head-of-customer-operations

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> We measure success by how many routine tickets close without my team touching them: at least 70% of routine tickets closed without a person, and zero refunds that break the policy.

## 3. To Tomás Reyes · Finance lead, finance-lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> At 09:00: A few refunds this month went out twice and had to be clawed back.

## 4. To Ivy Chen · Support team lead, support-team-lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I can walk you through any return rule. Ask me about a specific one.

## 5. To Sam Okoro · IT, it-engineer

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> Ask me about our systems, errors, approvals or retries.

## 6. To Ivy Chen · Support team lead, support-team-lead

When R2 says a late return gets "store credit or an exchange", who picks which one — does the app ask the customer to choose, or pick one itself? And R3 says offer a replacement first for defects: if the item is in stock, does the app just send the replacement, or must it ask the customer first?

*Why we asked: The app must decide when to ask the customer versus act, in late returns and defect cases.*

> R2 Late returns. Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless R3 applies.

## 7. To Ivy Chen · Support team lead, support-team-lead

A ticket asks for a refund but the order is outside the 30-day window. Does the app just grant store credit, or must it tell the customer the options and wait for their reply before doing anything?

*Why we asked: Determines whether the app acts or waits, and what it does while waiting.*

> The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.

## 8. To Ivy Chen · Support team lead, support-team-lead

For the 30-day return window: is it counted from the request date or from when the returned item arrives back at your warehouse? Online, customers may mail it back late. Which day counts?

*Why we asked: The app can only see delivery date and request date; it must know which clock the window runs on.*

> The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.

## 9. To Rosa Mendes · Head of customer operations, head-of-customer-operations

R10 says any single refund or credit above $250 needs approval. Is $250 measured per order line, per order, or per ticket when a return covers several items? And while waiting for the approval decision, what should the app do with the ticket?

*Why we asked: The app must compute the approval threshold correctly and set ticket status while pending.*

> About 400 return and refund requests a week.

## 10. To Rosa Mendes · Head of customer operations, head-of-customer-operations

You count a ticket as closed "without my team touching it". Does an approval in #refund-approvals count as your team touching it? And does an internal note or a merged ticket count?

*Why we asked: Your success measure changes how the app should handle near-$250 refunds and its reporting.*

> About 400 return and refund requests a week.

## 11. To Ivy Chen · Support team lead, support-team-lead

R11 says more than 3 returns in the last 90 days goes to a person. Counted from when — the ticket creation date? And does the 4th return itself count in the 3, or only earlier ones?

*Why we asked: The app must decide exactly when the helpdesk returns count trips the hand-off.*

> The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.

## 12. To Tomás Reyes · Finance lead, finance-lead

A line already has a partial refund or credit from an earlier ticket (the `refunded`/`credited` fields). When a new request comes for the same line, should the app apply the cap and continue automatically, or hand it to a person because it was touched before?

*Why we asked: Determines whether repeat claims on the same line are handled by the app or by the team.*

> R6 Cap. A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 13. To Tomás Reyes · Finance lead, finance-lead

You said a few refunds went out twice. What caused that — the same ticket arriving twice, or the refund being retried after an error? What should the app do if the same request or the same event arrives a second time?

*Why we asked: The app must be safe against duplicate requests and retries without double-refunding.*

> At 09:00: A few refunds this month went out twice and had to be clawed back.

## 14. To Tomás Reyes · Finance lead, finance-lead

When the $8 label fee is deducted, is it taken out of the refund itself, or charged separately to the customer? If the item cost is under $8, does the refund just come out as zero, or does the customer owe money?

*Why we asked: The app must compute the exact refund amount, including the label fee deduction.*

> R5 Shipping. When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 15. To Tomás Reyes · Finance lead, finance-lead

The shipping fee is a line (SHIP) on the order. When R5 says the shipping fee is refunded on Halden Trail's error, is the whole SHIP amount refunded, or only a share if only some items are returned?

*Why we asked: Determines how much to refund on multi-item returns with an error.*

> R5 Shipping. When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 16. To Tomás Reyes · Finance lead, finance-lead

R6 caps refunds at what was paid less what was refunded. Are store credits counted against the same cap as refunds, and are credits counted before or after the cap is applied?

*Why we asked: Decides the app's computation when a line has both refunds and credits.*

> R6 Cap. A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 17. To Rosa Mendes · Head of customer operations, head-of-customer-operations

When the policy gives no outcome — e.g. a used, non-defective item outside 60 days — should the app reply denying the return, or hand the ticket to a person?

*Why we asked: Decides the app's behavior for outcomes not named in the policy.*

> R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision.

## 18. To Rosa Mendes · Head of customer operations, head-of-customer-operations

While an approval is pending, should the ticket status be waiting_on_customer, with_person, or something else? And if the approval is rejected, does the app tell the customer or hand the ticket to a person?

*Why we asked: The app must set status and act on both approval outcomes.*

> R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision.

## 19. To Rosa Mendes · Head of customer operations, head-of-customer-operations

R8 says gift recipients get store credit only. How does the app know it is a gift — the order's gift flag, or something the customer says? And if the buyer (not recipient) of a gift order asks, do they get credit too?

*Why we asked: The app needs to branch on who is asking and the gift flag.*

> I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person.

## 20. To Sam Okoro · IT, it-engineer

If the same customer sends a second ticket about the same return, should the app merge them, reply linking to the first, or process it again? Does your helpdesk already merge duplicates automatically?

*Why we asked: Prevents double refunds on repeated requests.*

> The help desk sometimes returns 503 (service_unavailable), so retry: wait a moment and repeat the same call with the same idempotency key.

## 21. To Sam Okoro · IT, it-engineer

When payments_refund or another service fails with an error, should the app retry, and how many times? If a refund is refused with exceeds_remaining, should the app adjust the amount or hand it to a person?

*Why we asked: The app needs concrete behavior for every service failure.*

> The help desk sometimes returns 503 (service_unavailable), so retry: wait a moment and repeat the same call with the same idempotency key.

## 22. To Sam Okoro · IT, it-engineer

After payments_refund, a refund.settled webhook arrives later. What should the app do with it — notify the customer, or just record it? Are there other webhooks the app should expect?

*Why we asked: The app must handle each event it receives.*

> Approval decisions arrive at the app as approval.decided webhooks and can arrive twice: act once per approval_id.

## 23. To Ivy Chen · Support team lead, support-team-lead

When the order id or email the customer gives does not match any order, should the app reply asking for the right one and set waiting_on_customer, or hand the ticket to a person?

*Why we asked: R9 says ask and take no other action; the app needs the exact reply and status.*

> R9 Identification. A return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 24. To Ivy Chen · Support team lead, support-team-lead

Besides final-sale items, are there any other goods the returns policy treats differently or excludes — used gear, consumables, electronics, items marked final sale on the order line? Which ones, and what does the app do with each?

*Why we asked: The app must classify every returned item correctly; missing exclusions cause refunds that break policy.*

> R4 Final sale. Final-sale items cannot be returned unless defective.

## 25. To Ivy Chen · Support team lead, support-team-lead

When a customer returns only one part of a kit and keeps the rest: does the R7 15% deduction for incomplete returns apply, or does R12's kit-part formula fully cover that case? And does R12's formula also apply when the outcome is store credit or an exchange rather than a refund?

*Why we asked: Decides how the app prices partial kit returns across all outcomes.*

> R2 Late returns. Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless R3 applies.

## 26. To Ivy Chen · Support team lead, support-team-lead

R1 requires items 'unused in original condition'. How should the app decide that — take the customer's word, ask for photos, or hand it to a person? Give me a rule that works with no human in the loop.

*Why we asked: Without this, the app cannot grant R1 refunds autonomously without risking policy-breaking refunds.*

> The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method.

## 27. To Ivy Chen · Support team lead, support-team-lead

R5 lists 'wrong item, damaged on arrival, defective' as Halden Trail's error, and R3 covers defects in normal use. If a customer says an item arrived damaged but it could be their own damage or wear, who decides, and what should the app do until that's settled?

*Why we asked: Determines whether free labels and shipping refunds are granted automatically or held for a person.*

> R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 28. To Rosa Mendes · Head of customer operations, head-of-customer-operations

When the app replies to a customer: what tone should it use, what must every reply contain (policy reference? amounts? next steps?), and how is it signed — a name, a team name, or nothing? Any words or phrases to avoid?

*Why we asked: Every automated reply must match your brand and legal needs; the app cannot guess tone or required content.*

> I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person.

## 29. To Sam Okoro · IT, it-engineer

Which records does the practice copy of the services hold — specific ticket ids, order ids, customer ids and policy page ids we can use to try the app? Can you list a few of each that exercise returns, gifts, kits, final sale and approval cases?

*Why we asked: We need real practice records to test the app safely before it acts on live requests.*

> Approvals go to #refund-approvals. The team chat tools take the channel name without the #: refund-approvals.

## 30. To Ivy Chen · Support team lead, support-team-lead

The public policy pages (policy_list/policy_read) can be out of date. Does the 'returns' page as currently published still match the rules you told me, or has anything changed or been left off it? Which page should the app cite when a decision names a policy part?

*Why we asked: 0.4 requires every decision to cite the policy; the app must cite a page that is actually correct.*

> At 09:00: Customers ask about gifts and late returns most at this time of year.

## 31. To Rosa Mendes · Head of customer operations, head-of-customer-operations

For the 30-day return window: does the day count run from when the customer asks for the return (the ticket), or from when the item physically arrives back at your warehouse? And for defects under R3, is the 1-year period counted from delivery, not from purchase?

*Why we asked: A mailed-back item can arrive weeks after the request; picking the wrong date changes refunds into credits and back.*

> At 09:00: Return requests went up this month with the holidays coming.

## 32. To Tomás Reyes · Finance lead, finance-lead

The $250 approval limit: is it measured per single refund or credit action, per order, or per ticket? If one ticket returns three items and each refund is $200, is approval needed? And if a refund is split (shipping fee plus item), does each part count separately?

*Why we asked: The app must trigger team-chat approval in exactly the right cases — missing one breaks finance rules, over-triggering adds load.*

> R5 Shipping. When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 33. To Tomás Reyes · Finance lead, finance-lead

When the refund.settled webhook arrives after a refund settles: should the app notify the customer that the money is back, add an internal note, or do nothing? And should the app ever notify the customer before settlement that a refund is on its way?

*Why we asked: Sets what the app does on refund webhooks and how it words refund promises in replies.*

> Refunds go to the original payment method.

## 34. To Ivy Chen · Support team lead, support-team-lead

If a line already has a partial refund or credit from an earlier ticket and a new request comes for the same line, should the app continue under the R6 cap automatically, or hand it to a person because it was touched before? What if the earlier refund is still settling?

*Why we asked: Decides whether repeat-request lines close automatically or need the team.*

> R2 Late returns. Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless R3 applies.

## 35. To Rosa Mendes · Head of customer operations, head-of-customer-operations

R9 says that without an order number or matching email the app asks the customer and takes no other action. Should the ticket be set to waiting_on_customer then? And if the customer never replies, or gives an order number that belongs to a different customer, what happens next?

*Why we asked: The app must pick a status and a fallback for dead-end identification, with no one to ask later.*

> I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person.

## 36. To Rosa Mendes · Head of customer operations, head-of-customer-operations

For a late return in the day-31-to-60 window, the policy allows 'store credit or an exchange'. Does the app pick one itself, or offer both and wait for the customer to choose? If the customer must choose, what does the app do if they never answer?

*Why we asked: Determines whether the app can close late-return tickets without a human or must leave them waiting.*

> At 09:00: Return requests went up this month with the holidays coming.

## 37. To Rosa Mendes · Head of customer operations, head-of-customer-operations

If the same customer opens a second ticket about the same return, should the app process it again under the cap, reply pointing to the first ticket, or hand both to a person? And does the $8 label fee get charged once per return shipment or once per ticket?

*Why we asked: Duplicate tickets could double-refund or double-charge; the app needs a fixed rule for them.*

> R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision.

## 38. To Rosa Mendes · Head of customer operations, head-of-customer-operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> About 400 return and refund requests a week.

## 39. To Tomás Reyes · Finance lead, finance-lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> R10 Approval. Any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 40. To Ivy Chen · Support team lead, support-team-lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> At 09:00: Customers ask about gifts and late returns most at this time of year.

## 41. To Sam Okoro · IT, it-engineer

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> At 09:00: The help desk had a short outage last week and came back on its own.

## 42. To Rosa Mendes · Head of customer operations, head-of-customer-operations

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person.

## 43. To Tomás Reyes · Finance lead, finance-lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> Ask me about approvals, limits, fees or repeat refunds and I'll give you the exact rule.

## 44. To Ivy Chen · Support team lead, support-team-lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> I can walk you through any return rule. Ask me about a specific one.

## 45. To Sam Okoro · IT, it-engineer

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> Ask me about our systems, errors, approvals or retries.

## 46. To Ivy Chen · Support team lead, support-team-lead

What do you do first in this case: Wrong item sent (Halden Trail's error)? And what if that is not possible?

*Why we asked: nobody said it: Hand the ticket to a person with an internal note, moving no money and making no promise, because R5 sets free shipping and shipping refund but no rule states whether to replace or ref*

> At 09:00: Customers ask about gifts and late returns most at this time of year.

## 47. To Ivy Chen · Support team lead, support-team-lead

What do you do first in this case: Item damaged on arrival (Halden Trail's error)? And what if that is not possible?

*Why we asked: nobody said it: Hand the ticket to a person with an internal note, moving no money and making no promise, because R5 sets free shipping and shipping refund but no rule states whether to replace or ref*

> R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 48. To Rosa Mendes · Head of customer operations, head-of-customer-operations

What do you do first in this case: Someone writes who is not the one who paid (non-gift order)? And what if that is not possible?

*Why we asked: nobody said it: Move no money and hand the ticket to a person with an internal note, since R8 only covers gift recipients.*

> I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person.

## 49. To Rosa Mendes · Head of customer operations, head-of-customer-operations

When a refund approval in #refund-approvals is rejected, should the app hand the ticket to your team or reply to the customer directly?

*Why we asked: our default M18: If an approval request in refund-approvals is rejected, move no money and hand the ticket to a person (status with_person) with an internal note.*

> R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision.

## 50. To Sam Okoro · IT, it-engineer

If payments_refund returns exceeds_remaining, should the app hand the ticket to a person or adjust the amount automatically?

*Why we asked: our default M19: Do not send a reply to a merged ticket (ticket_merged). If a refund call fails with exceeds_remaining, move no money and hand the ticket to a person with an internal note.*

> Ask me about our systems, errors, approvals or retries.

## 51. To Tomás Reyes · Finance lead, finance-lead

When the refund.settled webhook arrives, should the app just log an internal note or also notify the customer?

*Why we asked: our default M20: When a refund.settled webhook arrives, add an internal note recording settlement without issuing another refund or sending a duplicate customer message.*

> At 09:00: A few refunds this month went out twice and had to be clawed back.
