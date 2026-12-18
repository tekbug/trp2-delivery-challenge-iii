# Design: what we chose, and why

Updated 16 December 2026. This is the reasoning. [ARCHITECTURE.md](ARCHITECTURE.md) has the parts and [PLAN.md](PLAN.md) the order
of work. The two pages we hand in are [DESIGN.md](../DESIGN.md) at the top of the repository.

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
| 4 | Products start from a base the harness owns: retries, repeat protection, step record. **Built** (`harness/base/`) | Agents write everything | These parts must be right every time and are the same for every client | It must be disclosed as ours, not as built by an agent |
| 5 | The key for a payment comes from ticket, line and action. **Built** (`harness/base/runtime.py`, rejects keys using `request_id`) | From the request id | The same request comes back later under a new id and must not pay twice | If a re-sent request also has a new ticket id |
| 6 | Versions are processes that share one product database. **Built** (`harness/base/store.py`, `harness/base/__main__.py`) | A container and a database each | The sandbox runs one container, and version 2 must finish approvals version 1 asked for | A change that alters stored data needs care |
| 7 | What is opened after a change order waits for the new version. **Built** (`harness/channel.py`, `harness/store.py`) | The old version answers | The client's rule has already changed, and money paid by the old one cannot be asked back | If the change is not built before the shift ends |
| 7h | When a change fails, what waited for it goes to a person. **Built** (`hand_over` in every app, `harness/channel.py`) | The old version decides it by the old rules | The user's decision, 16 December. The reasons are below | A client where nobody is there to take it. Then the waiting itself must raise an alarm |
| 7a | A version finishes what it began, also after the switch. **Built** (`begun_by` in `harness/base/`) | The new version takes over | It made the promise. And nobody has to write code that knows both sets of rules | Work that stays open for months, through many versions |
| 7e | The mold follows every case that a rule names to its end, and names the sentence that says so. Code asks about the rest. **Built** (`harness/mold.py`) | One statement per rule | Rules name cases that no rule settles, and a list of rules hides that (E013) | A case that nobody names at all |
| 7f | Where the rules leave a choice and the customer made none, the app offers and waits. **Built** | Choosing for them | Money that moved cannot be asked back | A client who wants the fewest messages. Then a person says so, and the mold follows |
| 7g | Before building, try the services on the client's practice copy, and give the answers to builder and judge. **Built** (`harness/practice.py`) | Building from the list of tools | The list says what goes in, never what comes out (E011) | A service whose practice copy differs from the real one |
| 8 | The judge is Claude Opus 5.5 and never builds. GLM and Neon build. **Built** (`harness/judge.py`, `assert_disjoint_models`) | The same model with another prompt | The same model makes the same mistake twice. Week 1 followed the same rule: when Opus joined the router's list, Neon took over as judge | All three can misread a vague rule. Our base and mock were written with Claude too, so the judge may share blind spots with those |
| 7b | The mold cites sentences by number, and code fills in the words. **Built** (`harness/mold.py`) | Letting the model quote | A number cannot be misquoted, and code can see which sentences nobody used | A right source with a wrong meaning. The judge reads the conversation for that |
| 7c | Code keeps the interview's checklist: 15 subjects, two fixed questions, and gaps in the client's own numbering. **Built** (`harness/discovery.py`) | Asking the model to cover everything | GLM never reached whole subjects, though its instructions listed them (E010) | A subject that is not among our 15, if the client does not number their rules |
| 7i | As soon as anyone names a scheduled job, code asks everyone what belongs in it. **Built** (`JOB_QUESTION` in `harness/discovery.py`) | Leaving the follow-up to the model | Whoever knows that a job comes seldom knows what belongs in it, and the model was satisfied with the first answer (E021) | A job that nobody calls by its `schedule.` name |
| 7d | Every default carries its reason, and is asked about while questions are left. **Built** | Guessing quietly | A default is a question we forgot to ask | When nobody knows the answer |
| 7j | GLM asks, Neon writes. Nobody else checks the rules. **Tried the other way** (E022) | Spark 1.3 for both, with Gemini Decision 2 as the checker | Spark heard the same facts and put its own ideas among the client's. Decision 2 doubted most good rules too | When a test shows a checker that tells a vague rule from a clear one |
| 8b | The judge reads the people's own words, not only the mold. **Built** (`harness/judge.py`) | Checks written from the mold alone | Neon writes the mold. If it misread a rule, checks made from the mold would repeat the mistake | If the question was never asked, nobody has the answer |
| 8j | When the rules and the conversation differ: the client's words win, then the written rule, also a default. A rule with two readings is checked only for what is true in both. **Built** (`EXAMINER_PROMPT`) | Letting the judge choose its own reading | They differ mostly where the client said nothing, and there the builder can only know the rule (E023) | A rule that is wrong and that nobody spoke about |
| 8c | The judge writes the checks and code runs them. **Built** (`harness/judge.py`, `harness/gate.py`) | Asking the judge "is this good?" | Pass or fail must be the same every time, and an opinion is not | Tone and wording, where an opinion is all there is |
| 8d | The judge writes a sum, and code works it out. **Built** | Trusting its number | Opus got an expected amount wrong, and the gate believed it (E013) | A sum that the formula cannot express |
| 8i | When a check is red, the examiner looks at it again before a repair is paid for. **Built** (`Examiner.second_look` in `harness/judge.py`) A check that a repair did not fix is looked at once more, and the examiner hears what it told the builder. An order stops only when a repair helped nothing and the look learned nothing new (`LOOKS_A_CHECK`, `learned` in `pipeline.py`). | Repairing at once, or looking only after a repair has failed | A look costs about 6 cents and a repair 25. The builder hears one clear fault instead of a list (E020) | An examiner that misreads the same rule twice. Then the check stands, and the app does not go live |
| 8k | Every suite has one shape: one check a rule, at its limit; a second just past it only where the rule moves money or needs a sign-off; at most 24 in all; the safety check, the hand-over and the jobs beside. Code keeps to it (`kept_to_the_shape`), and the judge's share is $0.60, with $0.75 kept after it for the build, the gate, the second look and a repair. **Built** (`harness/judge.py`) | As many checks as the rules allow, as Opus chooses | The same client got 19 checks once and 31 the next time, for $0.37 and $0.53. The 31 left a repair $0.25, and the order ran dry at 31 of 32 (E025, E026). At $0.45 the judge was cut off at 12 checks (E026) | A rule with three limits that each move money gets two checks |
| 8l | A live version learns from its own traffic. The app records what each service answered (`world.answered`, `world.refused` in `base/runtime.py`). Code compares those answers with the answers of the hidden checks (`unlike_the_real`). When they differ, the judge puts its checks in the real shape (`Examiner.in_real_shape`), the builder rebuilds from the real answers with no word of the checks (`LIVE_PROMPT`), the gate decides, and the repair goes live beside the old build under the same rules version. Once a version, only on money the order has left (`_learn_while_live` in `pipeline.py`). **Built** | Keeping one run's real answers for the next build; or waiting for the change order | The first would fix a rerun of the same client and nothing for a new one, so it is client-specific (the user, 18 December). Waiting cost every case before the change, and the change was built from the same guesses (E027) | The cases that arrive before the repair is live still meet the guesses. A repair that finds less than $0.30 left in the order does not start |
| 9 | Builders run in a box: a container on a network whose only way out is our model gateway, which holds the key and the money. **Built** (`harness/stages.py`) | Telling them not to look | In Week 1 a model went looking for the answer until the network was cut | In the sandbox there is no Docker. There the builder is a separate system user with a local gateway, and only the sandbox limits its network. **Built** |
| 8e | A change amends the mold, the checks and the code. **Built** (`harness/change.py`) | Starting again from the request | Faster and cheaper, and what did not change cannot break unseen: the old checks run too | A change that turns the whole app around |
| 8h | After a change the examiner sends only what is different, and says which old checks still hold. **Built** (`harness/judge.py`) | Sending every check again | Whole checks did not fit into its money (E014). An old check that it did not look at does not run on | A change so large that little is alike |
| 9b | A call that says nothing for 60 seconds is cut off. **Built** (`harness/box/gateway.mjs`) | Only a time limit for the stage | The line stayed open for 13 minutes (E014) | A model that thinks for a minute without a sign |
| 8f | A change wins over older rules, for exactly what it names. **Built** | Asking each time | It is the client's latest word. Their people only repeat the old rule when asked (E014) | A change that was badly thought through |
| 8g | An app with one failed check never goes live. **Built** (`harness/pipeline.py`) | Going live with a known gap | The user's decision, 15 December | When the money for fixes runs out, the order fails and the run has no app |
| 10 | Money checks must pass every time. **Built** (`ReleaseGate(money_repeats=2)`) | Passing 90%, as some factories do | One wrong payment is a failure, not a rounding error | |

### Why a person, and not the old version (7h)

In E019 the change failed and 16 tickets waited until the run closed. They need an end, and there were two to choose from.

1. **A wrong payment cannot be taken back. A late answer can be put right.**
2. **The old version is healthy and knowingly wrong.** The client said "starts now". In E015 it would have paid TK-120 ($172) and TK-124 ($240) without asking anyone. The new limit is $150.
3. **We cannot say which tickets the change does not touch.** Working that out is the very job that had just failed.
4. **The client already works this way.** Halden Trail gives its hard cases to a person (R11), so the team has a place for them. For every new client, discovery has to find that place.

**What it costs:** some of those tickets are routine, and the old version would have got them right. Now a person has to do them, and the grade may count them as missed. We take slow over wrong.

**What would change our mind:** checks that prove, ticket by ticket, that the change does not touch it. Then the old version could decide those.

## Models and routing

Set by the user on 14 and 15 December 2026: **three models from three makers.**

| Role | Model | Price per million tokens, in and out | Reached through |
| --- | --- | --- | --- |
| Weaker: reads | GLM 5.3, free (`z-ai/glm-5.3:free`) | $0 | OpenRouter, one shared provider that is often busy |
| Its backup | GLM 5.3, paid (`z-ai/glm-5.3`) | $1.40 and $4.40 | OpenRouter, pinned to Z.AI |
| Stronger: writes and debugs | Gemini 4 Neon (`google/gemini-4-neon`) | $3 and $15 | OpenRouter |
| Judge: never builds | Claude Opus 5.5 | $4 and $20 | Anthropic, with a key the builder never gets |

Two levels choose between them. Our harness picks who runs each **stage**. Inside the build stage, the router picks GLM or Neon for
each **call**. It is Week 1's router with nine changes, listed in [ROUTER.md](ROUTER.md).

| Stage | Who | Share of the $1 | Why |
| --- | --- | --- | --- |
| Discovery: ask | GLM, no router. Neon if GLM is down | $0.18, with the mold | Asking cost a sixth as much on GLM. Code keeps the checklist it would forget (E010) |
| Discovery: write the mold | Neon, at half price | in the same $0.18 | The builder sees only the mold, so this is where a mistake costs most. Measured: $0.08 to $0.12 for both |
| Plan and build | **Router: GLM and Neon** | $0.50 a try, never more than the order has left | This is the work the router was made for |
| Practice: try the client's services | GLM, no router. Neon if GLM is down | $0.04 | Easy work, and the answers are kept for the builder and the judge |
| Judge: write the checks | Opus | $0.34 | It must not be a builder |
| Read one live message | GLM first | Not part of an order | One small call per delivery. Measured on our mock's 46 tickets, and Neon takes over if GLM misreads |

The shares and the unassigned stage (live messages) are our proposal. The first whole app replaces the guesses.

**The settings are files, not code:** [policy.yaml](../router/policy.yaml) (the rules), [prices.json](../router/prices.json),
[models.json](../router/models.json) and [settings.json](../router/settings.json) (how Pi reaches and uses the models).

**Five choices matter more than they look:**

- **The free model has a backup.** It refused all 31 calls on the night we tried it (E006). Paid GLM takes over at about a cent a
  build, not Neon.
- **Neon is sold at half price for work that can wait** ("flex"). It answered every call in E010, so the mold is written there. Builds do
  not use it yet.
- **Paid GLM is pinned to one provider.** 50 offers of "GLM 5.3" cost from $0.07 to $2.10 for the same input, many of them shrunk to 4
  bits. Unpinned, both the price and the quality could change between calls.
- **A build starts at low effort.** At medium, Neon's thinking was 41% and 66% of the cost of two builds, and neither finished under
  $0.25 (E008).
- **The agent never holds a key.** In Week 1 an agent printed its own keys. In E008 a small gateway outside the container held the key,
  allowed only our models and stopped at a limit. The stage runner will work the same way.

**Does routing pay on new work?** A first sign says yes. One small page cost $0.137 routed and $0.213 on Neon alone, with the same 11
hidden checks passed every time (E008). That is two runs each, on one easy task.

**In Saturday's sandbox** there is no OpenRouter, only Sim Hours' own model service. So the harness reads which models that service
offers and keeps those of ours that are on its list. The rule that stays: the judge is never one of the builders.

## Money: $1 per order

A stage says the most it could cost **before it starts**. That amount is set aside, and the stage is refused if it would take the
order over $1. A stage that never reports its cost is counted at its maximum. Built: `OrderRun.stage` in
[orders.py](../harness/orders.py) and `begin_stage` in [store.py](../harness/store.py).

**Inside an agent stage** there are two limits. The router keeps each reply within the money left and stops when too little is left. The
gateway, outside the box, refuses every call once the share is spent. One call already under way can still pass the share by its own
cost: in the test, $0.60 was spent of $0.50. Discovery calls its models
directly, and refuses a call that could cost more than is left. The judge
has the same limit.

**Is $1 enough?** For a small change, yes: $0.12 to $0.15 (E008). For a first app, barely: $0.69 and $0.91 with one fix round
each, and neither passed (E013). The third passed the gate at once for $0.78 (E014). The base must do the hard parts,
so that agents write only the client's rules.
