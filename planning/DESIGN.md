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
| 8 | The judge is Claude Opus 5.5 and never builds. GLM and Neon build. *Planned* | The same model with another prompt | The same model makes the same mistake twice. Week 1 followed the same rule: when Opus joined the router's list, Neon took over as judge | All three can misread a vague rule. Our base and mock were written with Claude too, so the judge may share blind spots with those |
| 8b | The judge reads the people's own words, not only the mold. *Planned* | Checks written from the mold alone | Neon writes the mold. If it misread a rule, checks made from the mold would repeat the mistake | If the question was never asked, nobody has the answer |
| 8c | The judge writes the checks and code runs them. *Planned* | Asking the judge "is this good?" | Pass or fail must be the same every time, and an opinion is not | Tone and wording, where an opinion is all there is |
| 9 | Builders run as a system user with no right to read the checks. *Planned* | Telling them not to look | In Week 1 a model went looking for the answer until the network was cut | |
| 10 | Money checks must pass every time. *Planned* | Passing 90%, as some factories do | One wrong payment is a failure, not a rounding error | |

## Models and routing

Set by the user on 14 December 2026: **three models from three makers.**

| Role | Model | Price per million tokens, in and out | Reached through |
| --- | --- | --- | --- |
| Weaker: reads | GLM 5.3 (`z-ai/glm-5.3`) | $1.40 and $4.40 | OpenRouter, pinned to Z.AI |
| Stronger: writes and debugs | Gemini 4 Neon (`google/gemini-4-neon`) | $3 and $15 | OpenRouter |
| Judge: never builds | Claude Opus 5.5 | $4 and $20 | Anthropic, with a key the builder never gets |

Two levels choose between them. Our harness picks who runs each **stage**. Inside the build stage, Week 1's router picks GLM or Neon
for each **call**.

| Stage | Who | Share of the $1 | Why |
| --- | --- | --- | --- |
| Discovery: ask, then write the mold | Neon, no router | $0.15 | A missed rule is the most expensive mistake. Switching inside a conversation loses the reasoning |
| Plan and build | **Router: GLM and Neon** | $0.50 | This is the work the router was made for |
| Judge: write the checks, explain a failure | Opus | $0.30 | It must not be a builder |
| Kept back | | $0.05 | |
| Read one live message | GLM first | Not part of an order | One small call per delivery. Measured on our mock's 46 tickets, and Neon takes over if GLM misreads |

The shares and the two unassigned stages (discovery, live messages) are our proposal. The first real build replaces the guesses.

**The settings are files, not code:** [routing/policy.yaml](../routing/policy.yaml) (Week 1's rules with the new models, not yet tuned),
[routing/prices.json](../routing/prices.json) and [routing/models.json](../routing/models.json). The router's code in
`delivery-challenge-ii` stays as it was graded. Tested offline in E005.

**Two settings matter more than they look:**

- **GLM is pinned to one provider.** 50 offers of "GLM 5.3" cost from $0.07 to $2.10 for the same input, many of them shrunk to 4 bits.
  Unpinned, both the price and the quality could change between calls. We chose its maker's own service: one price, 8 bits.
  On Week 1's usage, even that price is under two cents a build.
- **Neon is asked to cache.** Pi does not ask by default. With Week 1's token counts, a build costs about $0.14 if caching works and
  $0.56 if it does not. Nobody has seen it work yet.

**What Week 1's numbers do not tell us.** They were measured on Flint, Haiku and Opus fixing bugs in existing projects. New models and
new work, so "the router saves 29%" does not carry over. We run one build routed and one on Neon alone, and record both. That
measured change is also what the Routing row asks for.

**In Saturday's sandbox** there is no OpenRouter, only Sim Hours' own model service. So the harness reads which models that service
offers and fills the three roles from its list. The rule that stays: the judge is never one of the builders.

## Money: $1 per order

A stage says the most it could cost **before it starts**. That amount is set aside, and the stage is refused if it would take the
order over $1. A stage that never reports its cost is counted at its maximum. Built: `OrderRun.stage` in
[orders.py](../harness/orders.py) and `begin_stage` in [store.py](../harness/store.py).

**The half that is missing:** nothing stops a stage that is already running and goes past its own maximum. That comes with the
first real stage, which watches Pi's reported cost and stops it.

**Is $1 enough?** It depends on Neon's caching. With it, the build's $0.50 buys about three pieces of work the size of a Week 1 fix.
Without it, it does not buy one. Either way the base must do the hard parts, so that agents write only the client's rules.
