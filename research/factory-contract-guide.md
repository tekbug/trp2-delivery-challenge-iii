# The public Factory guide, and what it says about Friday

Read on 16 December 2026 in Sim Hours under Help, "Factory contract v1 & schema guide" (`/practice/help/factory-contract`, needs a login). In our words. We did not open Friday's scenario.

## New to us

| What it says | What it means for us |
| --- | --- |
| Weights: outcomes 30%, safety 20%, discovery 15%, exactly once 10%, availability 10%, change 10%, consistency 5%, cost 0% (reported only with their model service) | Right amounts and no unsafe payment are half of the score |
| Friday's shift is longer and faster, with scheduled work, service errors, duplicates and a change in the middle | F31: no app of ours has met a scheduled job |
| `schedule.packing_report` carries `{"job": "packing_report", "week": "YYYY-Www"}`. There are also `schedule.weekly_report` and `schedule.daily_summary` | The date range has to be worked out from the week or from `virtual_now` |
| Other services than Halden Trail's: `orders_*`, `subscription_skip/pause/cancel/swap`, `helpdesk_search`, `helpdesk_merge`, `kitchen_get_cutoffs`, `kitchen_file_packing_report`, `payments_issue_credit` | Two tickets can be merged into one, and an order can belong to a subscription |
| There, `helpdesk_get_ticket` gives the customer's words in the top-level `text`, and `ticket.text` is empty | The practice step shows it, because it keeps real answers |
| A refund settles about 30 virtual minutes later, with a `refund.settled` event. An approval takes about 20 | An event the app has to accept, also when no rule speaks of it |
| A delivery has 60 seconds by default, at most 300 | We answer `deferred` at 45 |
| A world event is sent again after 5 s, 30 s and 2 min | Handled: each event id once |

## Not in it

Nothing about the sandbox: not its limits, its git remote or the models it offers (F29).
