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

> {"ok": true, "data": {"persona_id": "rosa", "reply": "We measure success by how many routine tickets close without my team touching them: at least 70% of routine tickets closed without a person, and zero refunds that break the policy."}, "error": null, "grade": null}

## 3. To Tomás Reyes · Finance lead, finance-lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "At 09:00: A few refunds this month went out twice and had to be clawed back."}, "error": null, "grade": null}

## 4. To Ivy Chen · Support team lead, support-team-lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "I can walk you through any return rule. Ask me about a specific one."}, "error": null, "grade": null}

## 5. To Sam Okoro · IT, it-engineer

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Ask me about our systems, errors, approvals or retries."}, "error": null, "grade": null}

## 6. To Ivy Chen · Support team lead, support-team-lead

When a customer asks for a refund within the 30-day window, the policy allows a full refund to the original payment method. Does the app also have the choice to offer store credit or an exchange instead, or is a refund the only outcome? If more than one is allowed, who picks: the app, the customer, or my team?

*Why we asked: Decides which of payments_refund, payments_credit or payments_exchange the app calls, and whether it must ask the customer first.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method."}, "error": null, "grade": null}

## 7. To Ivy Chen · Support team lead, support-team-lead

For a late return (day 31 to day 60), the policy says the customer gets store credit or an exchange. Who chooses between those two: the app on its own, or does the app ask the customer what they prefer, and what happens until they answer?

*Why we asked: Determines whether the app asks the customer, sets waiting_on_customer, or picks a default outcome itself.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method."}, "error": null, "grade": null}

## 8. To Ivy Chen · Support team lead, support-team-lead

The 30-day return window is counted from the delivery date, day 0. If the order has no delivery date recorded yet (for example it was lost in shipping), what window applies and what does the app do?

*Why we asked: The app must decide the outcome when delivered_on is missing, not guess.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method."}, "error": null, "grade": null}

## 9. To Tomás Reyes · Finance lead, finance-lead

The $8 label fee for non-Halden-Trail-error returns is deducted once per return. Deducted from what: the refund for the returned item, from store credit, or billed separately? And if the refund amount is under $8, does the customer owe the difference?

*Why we asked: Fixes how the app computes the refund/credit amount when the label fee applies.*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "R5 Shipping. When the return is Halden Trail's error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return."}, "error": null, "grade": null}

## 10. To Tomás Reyes · Finance lead, finance-lead

You said some refunds went out twice this month. How should the app check that a refund or credit has not already been issued for the same order line, and what should it do if a second request arrives for a line that was already refunded or credited in full?

*Why we asked: Guards against double refunds, which is one of your stated failure cases.*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "R6 Cap. A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them."}, "error": null, "grade": null}

## 11. To Tomás Reyes · Finance lead, finance-lead

The approval limit is $250 per single refund or credit. Is it counted per order line, per ticket, or per order? For example, if a ticket asks for two refunds of $150 each on the same order, does that need approval?

*Why we asked: Determines whether the app compares each payments_refund call to $250 or the ticket total.*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "R10 Approval. Any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not."}, "error": null, "grade": null}

## 12. To Sam Okoro · IT, it-engineer

For approval requests in team chat: while a refund over $250 waits for approval, what should the ticket status be, and what should the app do if no approval decision arrives: is there a time after which it should remind or escalate?

*Why we asked: Defines the app's handling of pending approvals and the approval.decided webhook timing.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Approvals go to #refund-approvals. The team chat tools take the channel name without the #: refund-approvals."}, "error": null, "grade": null}

## 13. To Sam Okoro · IT, it-engineer

payments_refund settles later with a refund.settled webhook, and some refunds went out twice. What should the app do if it calls payments_refund and gets an error or a timeout with no confirmation: retry the same call, or stop and hand the ticket to a person?

*Why we asked: Decides retry vs escalation on service errors so the app never issues an unconfirmed refund twice.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "The help desk sometimes returns 503 (service_unavailable), so retry: wait a moment and repeat the same call with the same idempotency key."}, "error": null, "grade": null}

## 14. To Rosa Mendes · Head of customer operations, head-of-customer-operations

For an unused item inside the 30-day window, R1 says the customer gets a full refund to the original payment method. If the customer asks for store credit or an exchange instead, may the app give that, or is a refund the only outcome? If more than one is allowed, who picks: the app, the customer, or your team?

*Why we asked: Decides which outcomes the app may give for in-window returns and who chooses.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "About 400 return and refund requests a week."}, "error": null, "grade": null}

## 15. To Rosa Mendes · Head of customer operations, head-of-customer-operations

For a late return on day 31 to 60, R2 gives store credit or an exchange. Who picks between credit and exchange: the app on its own, or does the app ask the customer? And until the customer answers, what happens to the ticket?

*Why we asked: Decides whether the app must ask and wait, or can close the ticket at once.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "At 09:00: Return requests went up this month with the holidays coming."}, "error": null, "grade": null}

## 16. To Rosa Mendes · Head of customer operations, head-of-customer-operations

If an order has no delivered_on date recorded (for example it was lost in shipping), what does the app do: which return window applies, or does that ticket go to a person?

*Why we asked: The app must place every ticket in a window; missing delivery date breaks the rule.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision."}, "error": null, "grade": null}

## 17. To Rosa Mendes · Head of customer operations, head-of-customer-operations

The $8 label fee is deducted once per return when it is not Halden Trail's error. Deducted from what: the item refund, the store credit, or billed separately? And if the amount to refund is under $8, does the customer owe the difference, and how is that collected?

*Why we asked: Changes the exact amount the app refunds or credits.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "About 400 return and refund requests a week."}, "error": null, "grade": null}

## 18. To Rosa Mendes · Head of customer operations, head-of-customer-operations

Is the $250 approval limit per order line, per refund or credit action, per ticket, or per order? For example, one ticket asking for two lines of $150 each on the same order: does that need approval?

*Why we asked: Decides when the app must wait for approval before paying.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "About 400 return and refund requests a week."}, "error": null, "grade": null}

## 19. To Rosa Mendes · Head of customer operations, head-of-customer-operations

For an exchange under R2 or a replacement under R3: if the new item's price differs from what was paid, is any difference refunded or charged, or is it always an even swap?

*Why we asked: The app must know whether an exchange can move money.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "About 400 return and refund requests a week."}, "error": null, "grade": null}

## 20. To Rosa Mendes · Head of customer operations, head-of-customer-operations

If a line already got store credit and the customer later asks for a refund instead, what does the app do: refuse, convert the credit, or hand it to a person?

*Why we asked: The app meets repeat requests on already-credited lines and must know the rule.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision."}, "error": null, "grade": null}

## 21. To Rosa Mendes · Head of customer operations, head-of-customer-operations

If a customer got a replacement or exchange item and is unhappy with the new item, can they return it? If yes, under which rule: the original order's dates, or a new window counted from when the new item arrived?

*Why we asked: Replacements have no clear return window; the app must decide their eligibility.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "At 09:00: Return requests went up this month with the holidays coming."}, "error": null, "grade": null}

## 22. To Ivy Chen · Support team lead, support-team-lead

R4 says final-sale items cannot be returned unless defective. Is there any other category of item with special rules, like used-outdoor gear, perishables, or gift cards? And if a final-sale item is defective, which rule applies: R3 replacement first, or is it different?

*Why we asked: The app must decide between rules for items that are not ordinary returns.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full."}, "error": null, "grade": null}

## 23. To Ivy Chen · Support team lead, support-team-lead

R8 says a gift recipient gets store credit only. How does the app know the customer is a gift recipient rather than the buyer: the gift flag on the order, what the ticket says, or something else? And can a gift recipient exchange as well as take credit?

*Why we asked: The outcome differs for gift orders; the app needs to detect them the same way people do.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R2 Late returns. Unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless R3 applies."}, "error": null, "grade": null}

## 24. To Ivy Chen · Support team lead, support-team-lead

R5 refunds the shipping fee when the return is Halden Trail's error: wrong item, damaged on arrival, or defective. How does the app decide which of these happened, and does anything else count as our error, like a delayed or lost delivery?

*Why we asked: Label fee and shipping refund depend on classifying the reason for the return.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full."}, "error": null, "grade": null}

## 25. To Ivy Chen · Support team lead, support-team-lead

For a defective item under R3, the customer gets a replacement first, then a refund if out of stock or declined. If the customer simply asks for money instead, does the app refuse, or give the refund?

*Why we asked: The app must know whether the replacement-first order is strict or a preference.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full."}, "error": null, "grade": null}

## 26. To Ivy Chen · Support team lead, support-team-lead

R7 gives a 15% deduction when an item is returned without parts it was sold with. Deducted from what amount, and does this apply to kit parts under R12 too? If a kit part is returned without the rest of the kit, is that R7, R12, or both?

*Why we asked: Two rules touch parts; the app must know which applies and how they combine.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R12 Kits. A returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices."}, "error": null, "grade": null}

## 27. To Ivy Chen · Support team lead, support-team-lead

I could not get this from Rosa: for an unused item inside the 30-day window, R1 gives a full refund. If the customer asks for store credit or an exchange instead, is a refund the only outcome, and who picks among them?

*Why we asked: The app needs to know which outcomes are allowed inside the window and who chooses.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method."}, "error": null, "grade": null}

## 28. To Ivy Chen · Support team lead, support-team-lead

For a late return on day 31 to 60, R2 gives store credit or an exchange. Who picks between them: the app, or the customer after being asked? And what happens to the ticket until they answer?

*Why we asked: The app must know whether to ask the customer and what to do while waiting.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method."}, "error": null, "grade": null}

## 29. To Tomás Reyes · Finance lead, finance-lead

The 1-year defect window under R3 is counted from delivery. If an item was already replaced once under R3, does the year reset from the replacement's delivery, or does the original delivery date still govern?

*Why we asked: The app must compute the defect window for replacement items.*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "R6 Cap. A refund or credit never exceeds what was paid for the returned items, less anything already refunded on them."}, "error": null, "grade": null}

## 30. To Sam Okoro · IT, it-engineer

You mentioned refunds that went out twice. Besides the app retrying a failed payments_refund call, can the same request or event reach the app twice on its own: the same ticket twice, a ticket merged with a duplicate, the same refund.settled webhook twice? What should the app do in each case?

*Why we asked: Duplicate refunds are your top failure measure; the app must know what repeats and how to keep from paying twice.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Approval decisions arrive at the app as approval.decided webhooks and can arrive twice: act once per approval_id."}, "error": null, "grade": null}

## 31. To Sam Okoro · IT, it-engineer

Which events and scheduled jobs will the app receive that are not a customer's message? I know of refund.settled and approval.decided webhooks. Are there others, and is there a daily job, for example for tickets waiting too long for the customer or for an approval that never came?

*Why we asked: The app must handle every event that will actually arrive; nothing can be added after it runs.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Approvals go to #refund-approvals. The team chat tools take the channel name without the #: refund-approvals."}, "error": null, "grade": null}

## 32. To Ivy Chen · Support team lead, support-team-lead

R11 lists injury or safety incident, legal threat, open payment dispute, and more than 3 returns in 90 days as cases that go to a person. From your ticket work: are there other cases that should always go to a person, for example a threat to leave a bad review, an accusation of fraud, or a customer asking for a manager?

*Why we asked: The app must hand over every case your team would want, not just those written in the policy.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "The day of delivery is day 0, so day 30 is inside a 30-day window and day 31 is outside. Prices include tax. R1 Return window. Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method."}, "error": null, "grade": null}

## 33. To Ivy Chen · Support team lead, support-team-lead

When a ticket names an order id or an email that does not match any order, or the named order is not the customer's own: what does the app do? Ask again, refuse, or hand it to a person? And how does it tell the order and the ticket belong to the same customer?

*Why we asked: Decides whether the app asks, refuses, or escalates when the order cannot be found or does not match.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R9 Identification. A return needs an order number or an email that matches the order. Without either, ask the customer and take no other action."}, "error": null, "grade": null}

## 34. To Sam Okoro · IT, it-engineer

When helpdesk_reply or helpdesk_note fails after retries, or payments_label fails, what should the app do with the ticket? And which of the payments services fail safely (refuse without side effects) versus which might act anyway?

*Why we asked: The app must know, for each failure, whether to retry, hand over, or stop, without double-paying or losing the ticket.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "The help desk sometimes returns 503 (service_unavailable), so retry: wait a moment and repeat the same call with the same idempotency key."}, "error": null, "grade": null}

## 35. To Rosa Mendes · Head of customer operations, head-of-customer-operations

For replies the app sends to customers: what tone should they use, what must every reply contain (for example the policy part it rests on, what happens next, by when), and how should it be signed? Any words the app must never use?

*Why we asked: Every customer-facing decision message must be written correctly with no one to check it live.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person."}, "error": null, "grade": null}

## 36. To Sam Okoro · IT, it-engineer

Does the practice copy of the helpdesk, payments and teamchat services hold records the app can be tried on? If so, which ticket, order, customer and approval ids should we test against, and are any of them good edge cases (gift, final sale, kit, over-250 refund)?

*Why we asked: The app must be tried on realistic records before it goes live; their ids can only be learned now.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Test mode only: every payment call goes to the test payment system, never live money."}, "error": null, "grade": null}

## 37. To Tomás Reyes · Finance lead, finance-lead

When an order has the gift flag set, R8 says the gift recipient gets store credit only. Should the app go by the gift flag on the order alone, or also by who is writing the ticket (the recipient's email vs the buyer's)? What if the buyer themselves asks for the refund on a gift order?

*Why we asked: The app must decide from the order data who counts as the gift recipient, or risk a cash refund that breaks R8.*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "At 09:00: A few refunds this month went out twice and had to be clawed back."}, "error": null, "grade": null}

## 38. To Rosa Mendes · Head of customer operations, head-of-customer-operations

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "About 400 return and refund requests a week."}, "error": null, "grade": null}

## 39. To Tomás Reyes · Finance lead, finance-lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "R10 Approval. Any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not."}, "error": null, "grade": null}

## 40. To Ivy Chen · Support team lead, support-team-lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "At 09:00: Customers ask about gifts and late returns most at this time of year."}, "error": null, "grade": null}

## 41. To Sam Okoro · IT, it-engineer

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> {"ok": true, "data": {"persona_id": "sam", "reply": "At 09:00: The help desk had a short outage last week and came back on its own."}, "error": null, "grade": null}

## 42. To Rosa Mendes · Head of customer operations, head-of-customer-operations

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person."}, "error": null, "grade": null}

## 43. To Tomás Reyes · Finance lead, finance-lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> {"ok": true, "data": {"persona_id": "tomas", "reply": "Ask me about approvals, limits, fees or repeat refunds and I'll give you the exact rule."}, "error": null, "grade": null}

## 44. To Ivy Chen · Support team lead, support-team-lead

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "I can walk you through any return rule. Ask me about a specific one."}, "error": null, "grade": null}

## 45. To Sam Okoro · IT, it-engineer

Your rules are numbered. Is there a rule R13, and what does it say?

*Why we asked: a number nobody has explained*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Ask me about our systems, errors, approvals or retries."}, "error": null, "grade": null}

## 46. To Ivy Chen · Support team lead, support-team-lead

What do you do first in this case: Wrong item sent (Halden Trail's error)? And what if that is not possible?

*Why we asked: nobody said it: Add an internal note, hand the ticket to a person, and take no payment action because no rule specifies whether a wrong item gets a replacement or a refund first.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "At 09:00: Customers ask about gifts and late returns most at this time of year."}, "error": null, "grade": null}

## 47. To Ivy Chen · Support team lead, support-team-lead

What do you do first in this case: Item damaged on arrival (Halden Trail's error)? And what if that is not possible?

*Why we asked: nobody said it: Add an internal note, hand the ticket to a person, and take no payment action because no rule specifies whether an item damaged on arrival gets a replacement or a refund first.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full."}, "error": null, "grade": null}

## 48. To Ivy Chen · Support team lead, support-team-lead

What do you do first in this case: Requester is not the buyer on a non-gift order, or buyer asks for a refund on a gift order? And what if that is not possible?

*Why we asked: nobody said it: Add an internal note, hand the ticket to a person, and take no payment action because the requester's eligibility is not covered by the rules.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R8 Gifts. A gift recipient gets store credit only."}, "error": null, "grade": null}

## 49. To Rosa Mendes · Head of customer operations, head-of-customer-operations

What do you do first in this case: Order with no delivery date recorded? And what if that is not possible?

*Why we asked: nobody said it: Add an internal note, hand the ticket to a person, and take no payment action because no delivery date is available to determine the return window.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "I want routine tickets closed without my team and the odd ones passed to us. Ask me about success or what comes to a person."}, "error": null, "grade": null}

## 50. To Ivy Chen · Support team lead, support-team-lead

For a wrong item or an item damaged on arrival, should the app send a replacement first like R3, refund right away, or hand the ticket to your team?

*Why we asked: our default M20: When a customer reports a wrong item or an item damaged on arrival, hand the ticket to a person with an internal note and take no payment action.*

> {"ok": true, "data": {"persona_id": "ivy", "reply": "R3 Defects. An item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full."}, "error": null, "grade": null}

## 51. To Rosa Mendes · Head of customer operations, head-of-customer-operations

When an order has no delivered_on date recorded, should the app always hand the ticket to your team?

*Why we asked: our default M21: When an order has no delivery date recorded, hand the ticket to a person with an internal note and take no payment action.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision."}, "error": null, "grade": null}

## 52. To Rosa Mendes · Head of customer operations, head-of-customer-operations

When a refund or credit request in #refund-approvals is rejected, should the app hand the ticket to your team rather than replying to the customer itself?

*Why we asked: our default M22: When an approval request in refund-approvals is rejected, take no payment action, add an internal note, and hand the ticket to a person.*

> {"ok": true, "data": {"persona_id": "rosa", "reply": "R11 Hand to a person. An injury or safety incident; a legal threat; an open payment dispute; more than 3 returns by the same customer in the last 90 days. Those tickets come to my team: pass them to a person and make no refund decision."}, "error": null, "grade": null}

## 53. To Sam Okoro · IT, it-engineer

When a ticket is merged into another ticket, should the app automatically follow the merged-into ticket id?

*Why we asked: our default M23: If a ticket has been merged into another ticket (ticket_merged), do not reply on the merged ticket and handle the request on the target ticket instead.*

> {"ok": true, "data": {"persona_id": "sam", "reply": "Ask me about our systems, errors, approvals or retries."}, "error": null, "grade": null}
