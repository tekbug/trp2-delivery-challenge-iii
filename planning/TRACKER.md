# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 15 December 2026, 09:00 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the front door, the mock of Sim Hours, the model router and the stage runner work. Nothing joins them yet, so **the
harness cannot build an app**. The Halden Trail run is due **Wednesday 16 December, 23:00 EAT**.

## Next: the first full path (plan step 3)

In this order. Each one ends in something that runs.

| # | Build | Done when | Start from |
| --- | --- | --- | --- |
| 3.1 | **Done 15 Dec.** Stage runner: `harness/stages.py` and `harness/box/` | A stage that fails, hangs or overspends is recorded as failed, never as done. Someone can stop it halfway (F3, F4, F12) | `tests/test_stage.py`, and one real build in E009: 11 of 11 hidden checks, $0.156 |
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

- **No pipeline calls `StageRunner` yet.** 3.4 does: build the product's repository, then `await runner.run(run, AgentStage(...), product)`.
  The runner already sets the money aside, passes the share to the router (`ROUTER_CEILING_USD`), starts at low effort, and lends and
  takes back the models' memory.
- **Clean up boxes left by a crash.** If the harness dies during a stage, its box ends by itself 30 seconds after the stage's time
  limit, but the stopped containers and the network stay. 3.4 should remove every `vdh-` container and network when the harness starts
  (F17).
- **Saturday's sandbox may not allow Docker** inside our own container. Then the box becomes a separate system user with no network
  but a local gateway, as DESIGN choice 9 first planned. Plan step 9.

## Traps we already paid for

- **Pi ends with exit code 0 even when it failed.** Look at the last message's `stopReason` and at the commit.
- **Pi reads its shortening limit under the router's name,** not the real model's. Leave `router/settings.json` as it is.
- **Start a build with `--thinking low`.** The router keeps the level Pi was started with.
- **Run a reference answer against new checks first.** E008's checks had a wrong expected order until we did.
- **Docker on this Mac reaches the host** at `host.docker.internal`, except from an `--internal` network, which reaches only the
  containers on it. That is how the builder's box works.
- **Planted bugs run four at a time.** A test that looks at Docker as a whole sees the other runs' containers. Check your own box by
  name, or a bug looks caught for the wrong reason.

## Names: fixed, and left on purpose

The names the comment review asked for were fixed on 15 December, among them `RestartablePipeline`, `lent_at_s`, `first_answer` and
`final_outcome`, `ProductRequest` and `ProductReply`, `replyLimitOrStop`, and amounts in `_cents`. Left as they are, on purpose:

| Name | Why it stays |
| --- | --- |
| `could` and `cached` in the models' memory | They are the keys of a file that already exists. Renaming them would make old memory unreadable |
| `trouble`, `sticky`, `prompt_ratio` | Keys in the policy and price files, which Week 1's frozen copies use too |
| `STRONGEST = 99`, the engine's `confidence` | Week 1's engine. Changing it means changing the engine's type, for no change in behaviour |
| The experiment scripts | They are the record of what ran. Changing them would make that record false |

## State of the checks

| Check | Result on 15 December, 09:30 EAT |
| --- | --- |
| `.venv/bin/python -m pytest` | 74 pass, 11 of them the stage runner's (they need Docker) |
| `(cd router && node --test test/*.test.ts)` | 79 pass |
| `.venv/bin/python scripts/plant_bugs.py` | 85 of 85 planted bugs caught, 13 of them in the stage runner |
| Our mock's full shift | 50 of 50 answered, **0 of 46 solved**, because there is no app (E003) |

**Money:** $4.50 of $6 left on the OpenRouter key. $1.50 went on E006, E008 and E009.
