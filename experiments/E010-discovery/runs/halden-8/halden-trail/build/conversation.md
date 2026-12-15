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

What are the outcomes we offer a customer on a return request? For example: refund to card, store credit, exchange, replacement, or something else. What decides which one the app gives, versus which one the customer can choose?

*Why we asked: The app must pick or offer the right outcome; every downstream action depends on this.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 6. To Rosa Mendes, head of customer operations

Is there a time limit on returns? For instance, how many days after delivery can a customer still ask for a refund, counted from the delivery date or from the order date? And what happens when the request is beyond that limit?

*Why we asked: Decides whether a request is in or out of policy and what to do when it is late.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Rosa Mendes, head of customer operations

What money is refunded? Is it the full line price, and is shipping refunded too? Are there amounts held back, capped, or rounded? Who pays the return label cost?

*Why we asked: Refund amounts and label costs must match policy exactly.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Tomás Reyes, finance lead

What is the approval limit for refunds — the exact amount above which a person must approve in team chat first? Is the limit on the total refund or per line, and is the limit itself included (i.e. exactly at the limit, no approval needed)?

*Why we asked: Determines which refunds the app can do alone and which wait for approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 9. To Ivy Chen, support team lead

What happens when a customer already got a refund, exchange or replacement on the same line before — for example they ask again on an order line that was partly refunded? Should the app refuse, refund the rest, or pass it to your team?

*Why we asked: The app must handle repeated or partial prior actions without double-refunding.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 10. To Ivy Chen, support team lead

Are customers treated differently based on return history — for example, a customer with many returns in the last N days gets a stricter or different outcome, or goes to a person? What is the exact rule?

*Why we asked: helpdesk_customer_returns exists; the app needs the rule that uses it.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.

## 11. To Rosa Mendes, head of customer operations

Are there items that can't be returned or are treated specially — for example final sale, worn items, gift orders, or certain categories? What is excluded from the normal policy, and what happens for those?

*Why we asked: The app must recognise and handle excluded or special items.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 12. To Ivy Chen, support team lead

When a customer says the item arrived damaged, faulty, or not what they ordered — what outcome does the policy give them then? Does the normal time limit or return-label cost still apply, and do you need proof like photos first?

*Why we asked: A large share of requests; the app needs the rule and the evidence step.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 13. To Ivy Chen, support team lead

Rosa couldn't answer questions about the returns policy, so I'm asking you. Ivy, the client mentioned rules R1 through R10 — so far I know R1, R3 and R10. What do R2, R4, R5, R6, R7, R8 and R9 say? Even short versions help.

*Why we asked: R2, R4-R9 are referenced by number but never stated; the app cannot apply them without the text.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full. R4: final-sale items cannot be returned unless defective. R7: an item returned without parts it was sold with gets a 15% deduction on that item. R8: a gift recipient gets store credit only. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 14. To Ivy Chen, support team lead

When an order line is part of a set or bundle (things sold together, like a tent with footprint and poles), what happens if the customer returns only one part of it? Is a partial refund allowed, and how is it calculated?

*Why we asked: The app decides refunds per line; bundled items may need different handling.*

> R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R12: a returned kit part is refunded at kit price × part list price ÷ the sum of the kit's list prices.

## 15. To Rosa Mendes, head of customer operations

Which kinds of tickets must always go to a person, no matter how clear the request is — for example gifts, high-value orders, legal threats, or anything else? Where is the line the app should not cross?

*Why we asked: The app needs a rule for when to stop and route to the team instead of deciding alone.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 16. To Ivy Chen, support team lead

When a customer's request is missing something — no order number, the item doesn't match any order, or the request is unclear — what should the app do? Ask the customer, or pass to your team, and if it asks, how many times before giving up?

*Why we asked: Decides whether the app asks via helpdesk_reply and when it sets waiting_on_customer or hands off.*

> R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 17. To Tomás Reyes, finance lead

If the same return request arrives twice (customer sends two messages, or the ticket is duplicated) and the app already refunded one, what should happen on the second one — refuse, do nothing, or pass to a person? And should payments_refund itself be retried if a call fails halfway?

*Why we asked: Duplicate requests and retried refund calls can cause double refunds; the app needs a defined behavior.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 18. To Sam Okoro, IT

You said the helpdesk sometimes returns 503 and to retry. For each service in the list — payments_refund, payments_exchange, payments_replacement, payments_label, teamchat_request_approval — what should the app do if the call fails or times out? Retry how many times, and what then?

*Why we asked: Failure handling per service determines safe fallback behavior on live requests.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 19. To Rosa Mendes, head of customer operations

Besides customer tickets, what events or scheduled jobs should the app react to — for example the approval.decided delivery from team chat, or anything arriving on a schedule? For each one, what should the app do when it lands?

*Why we asked: The app must handle approval decisions and any other non-customer event correctly.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 20. To Rosa Mendes, head of customer operations

How should replies to customers be written — tone, and what must every message contain (policy rule reference, refund amount, next steps, signature)? Who signs them, or are they from the company? Any wording to avoid?

*Why we asked: The app sends replies on its own; the required content and tone must be pinned down, including the policy reference the client asked for in 0.4.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 21. To Ivy Chen, support team lead

I still need R5 — nobody has told me what it says. Ivy, what does policy rule R5 state, even in a short version? Which requests does it apply to and what outcome does it give?

*Why we asked: The app must apply every policy rule; R5 is the only one still unknown, so it cannot be coded without it.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 22. To Rosa Mendes, head of customer operations

Rosa, you couldn't answer outcome questions before, so I'm asking you now: when a normal in-window return (R1) qualifies, is a refund to the original payment method the only outcome the app gives, or can the customer choose credit or an exchange instead? If they can choose, who decides when we don't know?

*Why we asked: Decides whether the app picks one outcome or offers a choice on a routine return; routing and reply content depend on it.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Tomás Reyes, finance lead

Tomás, R6 caps a refund at what was paid less anything already refunded. If the customer also has store credit outstanding on that line, does the cap count credit as already refunded? And who can approve paying above the cap, if anyone?

*Why we asked: The app must compute the exact refund ceiling per line before calling payments_refund.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 24. To Tomás Reyes, finance lead

For a normal R1 return, is the shipping fee refunded too, always, never, or only in some cases (like defective items)? If sometimes, what decides it? And does the return label cost come off the refund?

*Why we asked: payments_refund takes an optional shipping fee flag; the app must know when to include it.*

> R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 25. To Ivy Chen, support team lead

Ivy, when a customer asks again on a line that was already partly refunded or already exchanged or replaced: does the app refuse, refund what's left under R6, or pass to a person? Is there any limit on how many times a line can be handled?

*Why we asked: The app must decide on repeat requests against lines with prior refunds, exchanges, or replacements.*

> R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 26. To Ivy Chen, support team lead

Ivy, R1 covers unused items in original condition. If the item is used or worn but not defective, and we're within 30 days: what outcome does the customer get — store credit, nothing, or a person? And who judges 'original condition' from a message alone?

*Why we asked: The app needs a rule for worn-but-in-window returns; otherwise it must route these to a person or guess.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 27. To Tomás Reyes, finance lead

Tomás, the approval limit R10 is per single refund or credit. If one ticket refunds several lines and each is under $250 but the total is above, does approval apply? Is a return label fee or shipping refund counted into the amount for approval?

*Why we asked: Determines when teamchat_request_approval is called; getting this wrong either stalls tickets or breaches the limit.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 28. To Sam Okoro, IT

Sam, when an approval request has been sent but no decision has come back, how long should the app wait before doing anything (like reminding or passing to a person), and what should the ticket status be meanwhile? Is there any time limit on the approval itself?

*Why we asked: The app must handle the pending-approval state and set ticket status while waiting.*

> Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 29. To Ivy Chen, support team lead

Ivy, when the customer hasn't said which outcome they want and the request qualifies under R1 (refund, credit or exchange all possible), who chooses? If the customer can choose, does the app make the refund by default and mention the other options, or must it ask the customer first before acting?

*Why we asked: Decides whether the app can act on a valid request in one step or must always ask the customer to pick first.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 30. To Ivy Chen, support team lead

Ivy, on an unused in-window return the item may be used or worn but not defective. Who judges whether it is in 'original condition' from the customer's message alone — does the app take the customer's word, ask for photos, or send it to a person? And what outcome applies when it is worn?

*Why we asked: Determines whether the app can decide worn-item tickets or must escalate/ask.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 31. To Ivy Chen, support team lead

Ivy, R9 says we need an order number or a matching email before acting. When we ask the customer for it, how many times do we follow up, how long do we wait for the answer, and what happens then — solve, or hand to your team? What ticket status while we wait?

*Why we asked: Sets the follow-up loop and end state for tickets missing order details.*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R9: a return needs an order number or an email that matches the order. Without either, ask the customer and take no other action.

## 32. To Tomás Reyes, finance lead

Tomás, when the same ticket or request arrives twice after a refund was already issued, I understand R6 caps money at what was paid. What should the app do on the second request — tell the customer it was already handled, do nothing, or pass to a person? And are repeat exchanges or replacements on the same line allowed?

*Why we asked: Prevents double refunds and defines behavior for duplicate messages.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 33. To Rosa Mendes, head of customer operations

Rosa, how should replies to customers be written — what must every message contain (the policy rule it rests on, the refund amount, next steps, a signature)? Who signs them, a team name or no one? Any tone or wording to avoid, and do the same rules apply to internal notes and team chat posts?

*Why we asked: Every outgoing message depends on this; nothing about wording is known yet.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 34. To Rosa Mendes, head of customer operations

Rosa, besides customer tickets and the approval.decided decision from team chat, are there any other events or scheduled jobs the app should react to — for example a daily report of what it closed, or alerts when an approval sits unanswered? For each one, what should the app do when it lands?

*Why we asked: The app runs on its own; unknown scheduled jobs would be missed entirely.*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 35. To Sam Okoro, IT

Sam, you said retry the helpdesk on 503. How many times, with how long between retries, and what should the app do if it still fails — hold the ticket, put it with a person, or post to team chat? Same question for the payments calls when the idempotency key already exists.

*Why we asked: Defines failure handling for every service call; without it failures hang or repeat.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

## 36. To Tomás Reyes, finance lead

Tomás, R10 is per single refund or credit above $250. When one ticket pays several lines each under $250 and the total is above, is approval needed or not? And does the amount for approval include the refunded shipping fee or exclude the $8 label deduction?

*Why we asked: Decides exactly when the approval path triggers on multi-line tickets.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not. R5: when the return is our error (wrong item, damaged on arrival, defective), the label is free and the original shipping fee is refunded. Otherwise the shipping fee is not refunded and an $8 label fee is deducted once per return.

## 37. To Tomás Reyes, finance lead

Tomás, a customer returns an item inside the 30-day window, but it is used or worn and not defective — so R1's "unused, original condition" isn't met. I can see two readings: (a) the whole return is refused, or (b) it falls back to R2's store-credit/exchange outcome, or (c) it goes to a person to judge. Which is right? And does the app take the customer's own description of the item's condition, or must it ask for photos first?

*Why we asked: Decides the outcome for worn-condition returns, a large share of routine tickets; currently undefined.*

> Refunds go to the original payment method.

## 38. To Tomás Reyes, finance lead

Tomás, when a second ticket or message arrives for a line that was already fully refunded (R6 leaves nothing more to pay), what should the app do: reply to the customer that it was already refunded, solve the ticket silently, or hand it to a person? Same question for a customer asking again for an exchange or replacement on a line that was already exchanged or replaced once — is a second one allowed?

*Why we asked: Duplicate requests need a defined path or the app will guess between silent solve, reply, and escalation.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.

## 39. To Sam Okoro, IT

Sam, approvals can arrive twice as approval.decided. When a second copy of a decision already applied arrives, should the app ignore it, or act again? And when an approval request sits with no decision, how long should the app wait before reminding or passing to a person, and what ticket status holds while waiting — waiting_on_customer, with_person, or something else?

*Why we asked: Duplicate approval handling and the timeout determine whether refunds are double-applied or stall forever.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice.

## 40. To Sam Okoro, IT

Sam, on helpdesk 503 you said retry — how many times, with how long between tries, and what does the app do if it still fails: leave the ticket open, set it with a person, or post to team chat? Same for a payments call that fails after the idempotency key was sent — retry, or stop and pass to a person?

*Why we asked: Failure handling decides whether money calls are safe to retry and what happens to tickets when services are down.*

> Put an idempotency key on every money call. Approval decisions can arrive twice. Approvals go to #refund-approvals. Decisions arrive as approval.decided deliveries, and they can arrive twice. The help desk sometimes returns 503, so retry.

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

## 48. To Ivy Chen, support team lead

Should non-defective worn items within 60 days be refused automatically under R1/R2, or handed to your team?

*Why we asked: our default M19: If an item is used or worn and not defective, or if the customer's request is unclear or contradicts the order record, do not issue a refund, credit, or exchange automatically; hand t*

> R1: unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside. R2: unused items returned on day 31 to day 60 get store credit or an exchange, not a refund. After day 60, no return unless it is defective. R3: an item defective in normal use is covered for 1 year from delivery, worn or not. Offer a replacement first; if it is out of stock or declined, refund the item in full.

## 49. To Rosa Mendes, head of customer operations

When an approval in #refund-approvals is declined, should the app hand the ticket to a person or reply to the customer directly?

*Why we asked: our default M20: When an approval.decided delivery rejects a refund or credit request, do not issue any money or credit; set the ticket status to with_person and add an internal note so a person can f*

> R11: hand it to a person when there is an injury or safety incident, a legal threat, an open payment dispute, or more than 3 returns by the same customer in the last 90 days.

## 50. To Sam Okoro, IT

If help desk or payment calls still fail after retrying, should the app set the ticket to with_person and add an internal note?

*Why we asked: our default M21: When a ticket is waiting on a customer reply (such as missing order details under R9 or choosing between replacement and refund under R3), set the ticket status to waiting_on_customer*

> Put an idempotency key on every money call. Approval decisions can arrive twice. The help desk sometimes returns 503, so retry.
