# What Halden Trail's people told us

The request:

> Our holiday returns policy starts now. Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30. Store credit for late returns gets a 10% bonus on the credit amount, after the label fee. And finance wants to see more of the refunds: the approval limit drops to $150. Everything else stays the same.

## 22. To Rosa Mendes, head of customer operations

For orders delivered Nov 15–Dec 31 that get 45 days for a full refund, when does the store-credit-only late window run (day 46 to day 75?), and after which day are no returns allowed if not defective?

*Why we asked: R1/R2 define the day 31–60 store-credit band and the day-60 cutoff; the holiday rule only changes the full-refund window, leaving the late-return and cutoff dates undefined for these orders.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Rosa Mendes, head of customer operations

Does Nov 15–Dec 31 mean those dates every year, or just the upcoming holiday season?

*Why we asked: Every refund path checks the delivery date against these bounds, so the app needs to know whether the rule is a recurring annual window or one-time.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 24. To Tomás Reyes, finance lead

When the 10% bonus is added to a late-return store credit, is the approval limit ($150) checked on the credit amount before or after the bonus is added?

*Why we asked: R10 requires approval over the limit for store credits; whether the bonus counts could flip a credit from no-approval to needing approval.*

> R10: any single refund or credit above $250 waits for approval in #refund-approvals. $250 exactly does not.

## 25. To Tomás Reyes, finance lead

Can the 10% bonus push a store credit above what the customer paid for the item, or is the credit capped at the amount paid?

*Why we asked: R6 caps refunds and credits at what was paid less prior refunds; the bonus could exceed that cap and the change does not say whether R6 still limits it.*

> R6: a refund or credit never exceeds what was paid for the returned items, less anything already refunded on them.
