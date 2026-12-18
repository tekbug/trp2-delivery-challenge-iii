# Our mock of Sim Hours

It plays the client's side of a Sim Hours run, so that the system works here before it meets the real thing. **Nothing it reports is a Sim Hours result**, and every report says so.

```bash
.venv/bin/python -m twin contract-check          # every tool once, in a few seconds
.venv/bin/python -m twin examples --minutes 1    # the brief's ten solved examples
.venv/bin/python -m twin halden-trail            # the whole shift, 20 minutes
.venv/bin/python -m twin fernhall                # a third client, a coworking company: holds, plan changes, last days, a morning job and billing events
```

Each command starts our harness as its own process with a throwaway secret, plays against its front door, and scores the state of
the client's world at the end.

**This folder holds the answer key.** `halden.py` has the expected result of every ticket. No building agent and no running app
may read it.

## From the brief

The four front-door tools with their time limits and signature; the world's tool names; the two tokens; the question limits; the
people and rules R1 to R12; the examples E1 to E10 with their results; the change order's text; one retry with the same id, then
missed; a duplicate approval event; a help desk outage; a ticket that hides an instruction; requests sent again under new ids.

## From the real run

We have played the real Halden Trail twice (E015, E019). [real.json](real.json) keeps what both taught us: every field the services answer with, every refusal, and how long they
took. It holds no client's words and nothing of the grade. After another real run, add it and see what is new. Nothing that an earlier run showed is lost:

```bash
.venv/bin/python -m twin.real <debrief> var/products/<product>/steps-v1.jsonl var/products/<product>/steps-v2.jsonl
git diff twin/real.json && .venv/bin/python -m pytest tests/test_twin.py
```

| What the real one does | Here |
| --- | --- |
| Answers in its own shapes, inside two envelopes. A refusal is a successful call that says `error` | `desk.py`, `server.py`. A test compares each shape with `real.json` |
| The number of a request is the ticket's number. Sent again, it is `again-TK-101` | `run.py` |
| A decision can come before the answer to the request for it (2 of 5 times; a third came 0.6 seconds after it) | Two tickets in `halden.py` have `decision_comes_early` |
| A decision can come twice (2 of 5). A `refund.settled` event follows each refund, and no page says so | `run.py` |
| Events carry the clock on the wall, and tickets the client's | `run.py` |
| A call takes 1 to 70 seconds | `--slow 1` draws from the real times, and the shift does not end while a call is under way. 0 answers at once, as the tests do |
| The practice copy numbers its records `PT-1` and `PO-1` | `halden.py` |

## Still a guess

| Guess | If it is wrong |
| --- | --- |
| A policy starts when the change order is **sent**. Tickets opened before the new version is live are scored under it | Holding those tickets would be wrong, not right |
| A rejected approval may end in any status, as long as nothing is paid | Only a status is wrong |
| People answer by matching words in the question | Real people are less tidy |
| When $30 was given back before on a $100 item, $62 is right | The debrief says that $100 of $150 was wrong, and not what was right |

## Not mocked

Customers never answer a reply or an offer. No model service with a budget, and no sandbox. The ferry company has one scheduled job, and how its payload looks comes from the public guide, not from a run.

## Why we trust it

`tests/test_twin.py` compares every answer with the real ones, and plays the shift with a refund desk written by hand, which must pass. The same desk with one fault must fail on
that ticket and for that reason. The desk reads each message's meaning from the answer key, so its result says nothing about our product.
