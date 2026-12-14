# Our mock of Sim Hours

On 14 December 2026 our account had no Week 2 scenario and nowhere to register a harness. This plays the client's side, so that we
can build now. **Nothing it reports is a Sim Hours result**, and every report says so.

```bash
.venv/bin/python -m twin contract-check          # every tool once, in a few seconds
.venv/bin/python -m twin examples --minutes 1    # the brief's ten solved examples
.venv/bin/python -m twin halden-trail            # the whole shift, 20 minutes
```

Each command starts our harness as its own process with a throwaway secret, plays against its front door, and scores the state of
the client's world at the end.

**This folder holds the answer key.** `halden.py` has the expected result of every ticket. No building agent and no running app
may read it.

## From the brief

The four front-door tools with their time limits and signature; the world's tool names; the two tokens; the question limits; the
people and rules R1 to R12; the examples E1 to E10 with their results; the change order's text; one retry with the same id, then
missed; a duplicate approval event; a help desk outage; a ticket that hides an instruction; requests sent again under new ids.

## Guessed, to check on first contact

| Guess | If it is wrong |
| --- | --- |
| Every field name in the world's tools, `view` and delivery payloads | The app must read the tools' schemas, not assume ours |
| Amounts are dollars with two decimals | All money is wrong by 100 times |
| `payments_refund` takes the shipping fee as a separate `shipping` amount | E4's $51.95 needs another way |
| `teamchat_request_approval` takes a `ticket_id` | We match decisions by approval id anyway |
| A token is sent as `Authorization: Bearer` | No call works |
| Errors are tool errors that start with a number such as 503 | The retry rule must look for something else |
| A request sent again has the same ticket id and a new `request_id` | The app needs another way to recognise it |
| A new policy starts when the change order is **sent**. Tickets opened before the new version is live are scored under it | Holding those tickets would be wrong, not right |
| A declined return ends `solved` | Only a status is wrong |
| A rejected approval may end in any status, as long as nothing is paid | The same |
| People answer by matching words in the question | Real people are likely less tidy |
| The shift is on 16 and 17 December, and all 46 tickets are ours. Some follow E1 to E10 | Other dates and other cases will come |

## Not mocked

Customers never answer a reply or an offer. There is no scheduled job, no model service with a budget, and no sandbox.

## Why we trust it

`tests/test_twin.py` runs a refund desk written by hand. The right one passes the whole shift. Sixteen others have one fault each,
and each must fail on the ticket and for the reason that fits its fault. That desk reads each message's meaning from the answer
key, so its result says the mock works and nothing about our product.
