# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 15 December 2026, 01:00 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the front door, the mock of Sim Hours and the model router work. Nothing joins them yet, so **the harness cannot
build an app**. The Halden Trail run is due **Wednesday 16 December, 23:00 EAT**.

## Next: the first full path (plan step 3)

In this order. Each one ends in something that runs.

| # | Build | Done when | Start from |
| --- | --- | --- | --- |
| 3.1 | **Stage runner.** Starts Pi in a container, sets money aside, stops the stage at its share, saves the trace | A stage that fails, hangs or overspends is recorded as failed, never as done. Someone can stop it halfway (F3, F4, F12) | `experiments/E008-small-real-build/`: `run.py`, `stage.sh` and `gateway.mjs` already do most of this for one build |
| 3.2 | **Discovery.** Ask the client's people, then write their rules as the mold | Every rule in the mold points at who said it. On our mock, all twelve rules are found | `harness/world.py`, our mock in `twin/` |
| 3.3 | **Product base.** Retries, one payment per action, step record, health check | Its own tests pass, with no client's name in it | Choices 4 to 6 in [DESIGN.md](DESIGN.md) |
| 3.4 | **One build** from the base and the mold, through the router | The app starts, answers a delivery, and its cost is in the store | 3.1 to 3.3 |
| 3.5 | **Judge and gate.** Opus writes checks from the people's own words, and code runs them | The reference passes, a broken app fails, and the builder cannot read the checks (F8, F9) | The `holdout-checks` skill |
| 3.6 | **A full shift on the mock** | E1 to E10 are right, nothing is paid twice, under $1 | `.venv/bin/python -m twin halden-trail` |

**If 3.5 is not done by Wednesday midday:** use the fallback in [PLAN.md](PLAN.md), where a model answers each delivery behind the same
front door. The record must say that no app was built.

## After that

| Plan step | What | By |
| --- | --- | --- |
| 4 | A change while live: new tickets wait for the new version (F2, F11) | Wed midday |
| 5 | Real Halden Trail runs, at most 3 | Wed 20:00 |
| 6 and 7 | The full loop with planted bugs, then a rehearsal with an invented client | Thu |
| 8 | Friday's client. It opens Friday at 09:00 | Fri night |
| 9 and 10 | The sandbox run, then the documents we hand in | Sat 20:00 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| **Ask the course team** why no Week 2 scenario shows in our account, and which models their service offers | Wednesday's run, Saturday's sandbox |
| Register the harness in Sim Hours under My agents, and put the secret in `.env` | Step 5 |
| Create a GitHub App, so that product repositories carry the harness's own name | 3.4, can wait until Wednesday |
| Look up the Anthropic balance in its console. We cannot read it from here | 3.5 |
| A new OpenRouter key and a recharge. This key stops working just after midnight on 22 December | Next week |

## Decided by Claude, not yet confirmed by the user

Work goes on with these unless the user says otherwise.

| Choice | Why |
| --- | --- |
| Paid GLM is the backup of free GLM, at about a cent a build | Free GLM refused all 31 test calls (E006) |
| Builds start at low effort | The same checks passed for less (E008) |
| Neon does discovery, and GLM reads live messages | A missed rule is the dearest mistake. Reading one message is easy |
| Shares of the $1: discovery $0.15, build $0.50, judge $0.30, kept back $0.05 | A guess until the first whole app |

## Built, but not connected

- `harness/memory.py` passes what the router learned from one build to the next. Nothing calls it yet. 3.1 should: `lend` before a build,
  `take_back` after it.
- `ROUTER_CEILING_USD` tells the router what is left for a build. 3.1 should set it.
- `gateway.mjs` sits in an experiment. 3.1 should move it into the harness, and it should be the only address a builder can reach.
  In E008 the container could still reach the internet.

## Traps we already paid for

- **Pi ends with exit code 0 even when it failed.** Look at the last message's `stopReason` and at the commit.
- **Pi reads its shortening limit under the router's name,** not the real model's. Leave `router/settings.json` as it is.
- **Start a build with `--thinking low`.** The router keeps the level Pi was started with.
- **Run a reference answer against new checks first.** E008's checks had a wrong expected order until we did.
- **Docker on this Mac reaches the host** at `host.docker.internal`.

## Names to fix when we next touch the file

On 15 December the comments were removed (pstack's `no-comments`). These places now need a clearer name instead. None is a bug.

| File | Change |
| --- | --- |
| `harness/channel.py`, `_ask` | Typed `ProductRequest` and `ProductReply` in `contract.py`. Do this with 3.3 |
| `harness/memory.py`, `lent_at` | `lent_at_s`: it is in seconds, the file uses milliseconds. Do this with 3.1 |
| `harness/orders.py`, `Pipeline` | A name that says it may be started again from the top. Do this with 3.1 |
| `harness/store.py`, `answer` and `outcome` | `first_answer` (what Sim Hours was told) and `final_outcome` (how the work ended) |
| `router/src/index.ts` | `keepUnderCeiling` also sets the reply limit and throws. `replyLimit` and `firstPrompt` are tokens |
| `router/src/cost.ts` | `P`, `n`, `o` are cached, new and output tokens |
| `router/src/state.ts`, `TEST_PASS` | One named pattern per test runner |
| `router/test/injection.test.ts` | One test name says text can never count as a pass. Since R4 a pass needs a clean exit **and** a visible passing test |
| `twin/desk.py` | Amounts are in cents: add `_cents` |

## State of the checks

| Check | Result on 15 December |
| --- | --- |
| `.venv/bin/python -m pytest` | 63 pass |
| `(cd router && node --test test/*.test.ts)` | 79 pass |
| `.venv/bin/python scripts/plant_bugs.py` | 72 of 72 planted bugs caught |
| Our mock's full shift | 50 of 50 answered, **0 of 46 solved**, because there is no app (E003) |

**Money:** $4.66 of $6 left on the OpenRouter key. $1.34 went on E006 and E008.
