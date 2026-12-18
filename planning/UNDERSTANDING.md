# What we are building, and how we know

Updated 16 December 2026. Three kinds of statement, kept apart: what the course **asks**, what we **understood**, and what we
**guess**. When a guess is settled, move it and say how.

## In one paragraph

A system that builds and runs small business apps for clients it has never met. An order comes in. The system asks the client's
people what they know, writes the rules down, has AI agents build the app, releases it only when hidden checks pass, then passes
live requests to it. When the client changes a rule, it ships a new version without stopping.

**The product is that system, not a refund desk.** Halden Trail is a practice client. Friday's client is unknown, and the brief
says it wants something "that the refund desk does not cover".

## Asked, understood, done

| The course asks | What we understood | Where it is |
| --- | --- | --- |
| A front door with four tools | Sim Hours is the caller. Orders and live traffic come through the same door | Built, and used in two real runs (E015, E019) |
| Discovery, then a "mold" | The request leaves things out on purpose. People answer only what they are asked, at most 60 questions. Anything we fill in ourselves must be marked | Built |
| A home per product | The system makes the repository, issues and commits under its own name. If a person makes them, the row scores 1 | `harness/home.py` does this with a GitHub App. Tested against a fake GitHub, and not yet with a real App |
| Stages with routing, and a ledger | Each stage names a coding agent and a model. Every run of a stage is one record with its cost | Built: discovery, practice, judge, build, gate, each with its cost |
| Checks the builder cannot read, and a gate | The judge is a different model from the builders. Hiding is done by file permission, not by asking | Built. It let two apps through that were then wrong on 5 of 33 and 6 of 42 tickets (E014, E018), and the last one was right on all 42 |
| Deployment and traffic | One live version per product. The same request twice gives the same answer and does nothing twice | Front door, channel and standalone product base (`harness/base/`) and process manager built |
| Change while live | The old version keeps serving until the new one is healthy. No delivery is lost. New tickets follow the new rules, and what began before ends by the old ones | Live in the middle of a shift three times: Halden Trail (E015), and the ferry company twice, after 239 and 229 seconds (E018). **Failed once,** in the second real run (E019): a red hidden check stopped it, and the tickets after it waited until the run closed. Now they would go to a person |
| Guiderails | A budget and a kill switch per run. A customer's text is never an instruction | $1 cap, `var/STOP` kill switch, and untrusted-text reader framing built; per-order stop and live-traffic check open |
| To beat a general agent on the same shift | An app earns its place only by doing better than no app | Not measured |

## A system, not a task

| The same for every client | Different for each client |
| --- | --- |
| Front door, stored orders, traffic, the version switch | The mold: rules, reasons, defaults |
| Discovery's way of asking | The answers |
| Stages, ledger, cap, gate | The checks written from that mold |
| The base every product starts from: retries, repeat protection, step record | The app's rules and which services it calls |

**Proof so far:** a test fails if any name or term from the practice client appears in `harness/`
([tests/test_records.py](../tests/test_records.py), `test_the_harness_knows_no_client`). Everything about Halden Trail is in
`twin/halden.py` and the tests.

**Where it is not general yet:**

1. **The deadline.** We always answer within 45 seconds. The brief allows a scenario to set a deadline shorter than 60 seconds, and
   then we could miss every slow delivery.
2. **Two practice clients.** Halden Trail and an invented ferry company (E018). Only the second has a scheduled job, one (E021).
3. **Services.** Products must learn the client's services from the world's tool list, not from a list we wrote.

## How Week 1's router fits

**It does link, and the brief makes it optional:** each stage is routed to a coding agent and a model, and "Week 1's plugin can
route models inside".

| Level | Who decides | What it picks |
| --- | --- | --- |
| This week | Our harness | Which coding agent and which model setting runs each **stage** |
| Week 1 | The router, inside Pi | Which model answers each **call** within that stage |

We ran the Week 1 router in real Pi with a scripted model service ([E004](../experiments/README.md)) and found three gaps: it was
not a hard budget, it could not recover when a model was missing, and Pi reports success after a failed call. On 15 December we made
our own copy and closed the first two ([ROUTER.md](ROUTER.md)). The third belongs to the stage runner.

For this week the router chooses between **GLM 5.3** (weaker, reads, free, with the paid one as its backup) and **Gemini 4 Neon** (stronger, writes). **Claude Opus 5.5** is
the judge and never builds. [DESIGN.md](DESIGN.md) has the reasons and the prices.

## What we guess, and why

| Guess | Reason | How we will know |
| --- | --- | --- |
| Friday's app is again "rules, approvals and messages" in another trade | The contract, the approval events and the scoring are shared by every scenario. Public benchmarks of the same kind moved from [retail and airline to telecom and banking](https://github.com/sierra-research/tau2-bench) | Friday 09:00 |
| Some work arrives as `schedule.<name>`, not from a customer | The brief lists that kind, and Friday's page promises "work that is not a customer message" | Friday's brief |
| Saying an unclear point aloud gets more out of people than a broad question | In [34 recorded interviews](https://openportal.isti.cnr.it/data/2016/353983/2016_353983.postprint.pdf), naming an ambiguity often led people to say what they had left out. We read a summary, not the paper | Compare questions by what each one taught, in our conversation logs |
| A rule counts from the moment the client sends the change | The brief scores "how soon after the change order decisions follow the new rule" | The first real run |
| Requests sent again at the end carry the same ticket id | **Settled: they do.** They come with a new request id, such as `again-TK-101` | E015 and E019 |

## Not known

Which models the metered service offers (GLM and Neon may not be there), the sandbox's limits, and Friday's real deadline.
More in [research/factory-contract.md](../research/factory-contract.md) and, from the public guide, [research/factory-contract-guide.md](../research/factory-contract-guide.md).
