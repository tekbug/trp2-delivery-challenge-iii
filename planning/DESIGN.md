# Design: what we chose, and why

Updated 14 December 2026. This is the reasoning. [ARCHITECTURE.md](ARCHITECTURE.md) has the parts and [PLAN.md](PLAN.md) the order
of work. The one- or two-page `DESIGN.md` we hand in is written from this on Saturday. **Built** and **planned** are marked,
because most of this does not exist yet.

## The idea

**A model reads, code decides.** Models are good at understanding a message and at writing code. They are poor at giving the same
answer a thousand times. So one model call turns a message into typed facts, and the app's own code decides amounts, dates and
actions. Code can be checked before release.

## Choices

| # | We chose | Instead of | Because | Where it stops holding |
| --- | --- | --- | --- | --- |
| 1 | One door for orders and traffic. **Built** | A separate service for each | The contract asks for it, and one store knows every version and delivery | One machine. If it dies, everything stops until it restarts |
| 2 | Store first, answer second. **Built** | Answering, then working | A restart finishes whatever was accepted | Losing the disk |
| 3 | The answer is written once, apart from the outcome. **Built** | One status field | The same request must get the same answer, even after the work moved on | |
| 4 | Products start from a base the harness owns: retries, repeat protection, step record. *Planned* | Agents write everything | These parts must be right every time and are the same for every client | It must be disclosed as ours, not as built by an agent |
| 5 | The key for a payment comes from ticket, line and action. *Planned* | From the request id | The same request comes back later under a new id and must not pay twice | If a re-sent request also has a new ticket id |
| 6 | Versions are processes that share one product database. *Planned* | A container and a database each | The sandbox runs one container, and version 2 must finish approvals version 1 asked for | A change that alters stored data needs care |
| 7 | Deliveries opened after a change order wait for the new version. *Planned* | The old version answers | The client's rule has already changed | If the change is not built before the shift ends |
| 8 | The examiner is a different model from a different maker. *Planned* | The same model with another prompt | The same model makes the same mistake twice | Both can still misread a vague mold |
| 9 | Builders run as a system user with no right to read the checks. *Planned* | Telling them not to look | In Week 1 a model went looking for the answer until the network was cut | |
| 10 | Money checks must pass every time. *Planned* | Passing 90%, as some factories do | One wrong payment is a failure, not a rounding error | |

## Stages and routing

Two levels: the harness picks the agent and model setting for a **stage**; Week 1's router may then pick a model for each **call**
inside it. All of this is planned, and each choice needs a measured reason before it can be claimed.

| Stage | Model setting | Why |
| --- | --- | --- |
| Discovery: ask, then write the mold | One pinned model | Short conversation. Switching inside it loses the reasoning |
| Plan and build | Pi with **Week 1's router** | This is the work it was made for: a free model reads, the strongest writes. In Week 1 it cost 71% of the strongest model alone and passed the same 2 of 4 tasks that could be passed |
| Examine: write and run the checks | One pinned model **outside the router's list** | The router gives code changes to Opus. If Opus also wrote the checks, builder and examiner would share blind spots |
| Read one live message | One small pinned model | One call. There is nothing to route |

**What Week 1's numbers do not say.** They come from 5 tasks in existing projects. A new app from a base is different work, and on
one small task the router cost more than Opus alone ($0.1369 against $0.1249). So we run one build each way and record which was
better. That measured change is also what the Routing row asks for.

**What the router needs to fit** (tested in E004):

- its own policy file for this week, with a ceiling under the stage's share. The code in `delivery-challenge-ii` stays as graded
- a model list taken from what the service really offers, checked before the stage starts
- costs read from Pi's output, which has them with or without the router

## Money: $1 per order

A stage says the most it could cost **before it starts**. That amount is set aside, and the stage is refused if it would take the
order over $1. A stage that never reports its cost is counted at its maximum. Built: `OrderRun.stage` in
[orders.py](../harness/orders.py) and `begin_stage` in [store.py](../harness/store.py).

**The half that is missing:** nothing stops a stage that is already running and goes past its own maximum. That comes with the
first real stage, which watches Pi's reported cost and stops it.

**Is $1 enough?** In Week 1 one routed bug fix cost $0.21 on average and $0.31 at most. So $1 buys about three to five pieces of
work of that size. It is enough only if the base does the hard parts and agents write only the client's rules.
