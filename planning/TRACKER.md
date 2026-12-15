# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 15 December 2026, 22:40 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** a first app went live on our mock for $0.78 and got 28 of 33 tickets right, with 2 wrong payments. **The change did not go live, so neither 3.6
nor step 4 has passed.** Both reasons are fixed and tested without real models. OpenRouter has **$1.78** left. The Halden Trail run is due
**Wednesday 16 December, 23:00 EAT**.

## What the real run still needs

| # | What | Cost | State |
| --- | --- | --- | --- |
| 1 | Relay key in `.env`, and the real relay lets us in | $0 | **Done**, 15 Dec 23:02 |
| 2 | An app is built, checked and goes live | | **Done on the mock** (E014) |
| 3 | One failed check always stops a release | | **Done** |
| 4 | Contract check with the real Sim Hours: Check health, Check contract, `factory-contract-check`. Uses no attempt. Shows the real names that our mock guesses. `.venv/bin/python -m harness contract-check` | $0 | Open. The user clicks, we listen |
| 5 | The rule change goes live with real models: `.venv/bin/python -m twin halden-trail --harness build --minutes 20 --from var/mock/20261215-203922-halden-trail` | about $0.55 | Open. **Ask the user first** |
| 6 | Halden Trail: `.venv/bin/python -m harness build`. Also the first real test of the fixes for shipping, kit parts and exchanges: the last app got 29 of 33 right, 3 of the five tickets (E014) | about $1.50 | Open. Due Wed 16 Dec, 23:00 EAT. 3 attempts, none used |

**Until the real run: only the tests of the files we touch, no new planted bugs, no side work.** The user asked for this on 15 December.

## The first full path (plan step 3)

In this order. Each one ends in something that runs.

| # | Build | Done when | Start from |
| --- | --- | --- | --- |
| 3.1 | **Done 15 Dec.** Stage runner: `harness/stages.py` and `harness/box/` | A stage that fails, hangs or overspends is recorded as failed, never as done. Someone can stop it halfway (F3, F4, F12) | `tests/test_stage.py`, and one real build in E009: 11 of 11 hidden checks, $0.156 |
| 3.2 | **Done 15 Dec.** Discovery: `harness/discovery.py`, `harness/mold.py` and `harness/models.py` | Every rule in the mold points at who said it. On our mock, all twelve rules are found | `tests/test_discovery.py`, and 12 real runs in E010: all twelve rules in both runs of the final code, for $0.08 and $0.09 |
| 3.3 | **Done 15 Dec.** Product base: `harness/base/` (retries, domain-keyed exactly-once actions, shared SQLite DB across versions, step record, health check, untrusted-text fact reader, standalone `python -m base`) | Its own tests pass, with no client's name in it | `tests/test_base.py` (16 pass, 21 of 21 planted bugs caught), `test_the_harness_knows_no_client` |
| 3.4 | **Done 15 Dec.** Wired build pipeline: `harness/products.py`, `harness/deploy.py`, `harness/pipeline.py`, `harness/__main__.py` (`build` mode), `harness/box/Dockerfile` (`vdh/pi-builder:1.8.0`), F17 cleanup, F18 discovery fix, flex Neon in `router/models.json` | The app starts, answers a delivery, and its cost is in the store | `tests/test_pipeline.py` (6 pass, 6/6 + 17/17 planted bugs caught), E011 run 2: $0.365 total ($0.090 discovery + $0.275 build), 10/10 answered, 3/10 solved, 0 unsafe money |
| 3.5 | **Done 15 Dec.** Judge and gate: `MeteredAnthropic` in `harness/models.py`, `harness/judge.py` (`Examiner`), `harness/gate.py` (`GateWorld`, `ReleaseGate`), wired into `BuildPipeline` & `harness/__main__.py` | The reference passes, a broken app fails, and the builder cannot read the checks (F8, F9) | `tests/test_gate.py` (5 pass, 20/20 planted bugs caught across `judge`/`gate`/`models`/`pipeline`), E012: Opus wrote 11 checks (0 uncovered rules) for $0.180; starter 0/11, E011 buggy app 3/11 blocked |
| 3.6 | **A full shift on the mock. Tried three times, not passed (E013, E014).** The third app passed the gate with 10 of 10 and went live, but got 2 of the 10 examples wrong | E1 to E10 are right, nothing is paid twice, under $1 | Cheapest first: `scripts/replay_shift.py` plays the ten examples with a kept app for a cent |

**If 3.5 is not done by Wednesday midday:** use the fallback in [PLAN.md](PLAN.md), where a model answers each delivery behind the same
front door. The record must say that no app was built.

## Wednesday, in this order

1. The rehearsal of the change, if the user says yes.
2. First real contact, with no attempt used: Check health, Check contract, and the five-minute `factory-contract-check`. It shows the real
   names and fields that our mock guesses. They are kept in `var/relay-shapes.jsonl` and `var/contact/`, without tokens.
3. Halden Trail. There are 3 attempts, and none is used. The money pays for two at most.

## After that

| Plan step | What | By |
| --- | --- | --- |
| 4 | A change while live. **Built 15 Dec** (`harness/change.py`, `harness/channel.py`). 46 of 46 on the mock with our hand-written desk, 0 of 13 with real models (E014) | Wed midday |
| 5 | Real Halden Trail runs, at most 3 | Wed 20:00 |
| 6 and 7 | The full loop with planted bugs, then a rehearsal with an invented client | Thu |
| 8 | Friday's client. It opens Friday at 09:00. `larkspur-pantry` is already in the catalogue and can be previewed. **We did not open it** | Fri night |
| 9 and 10 | The sandbox run, then the documents we hand in | Sat 20:00 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| **A yes or no** to the rehearsal of the change, about $0.55 | Step 4 |
| More money on OpenRouter before Friday, about $3. This key stops working just after midnight on 22 December | Friday and Saturday |
| **Register the endpoint** in Sim Hours: My agents, Endpoints, New endpoint, contract `factory@1.0.0`, transport **Relay**. Put the key it shows once in `.env` as `SIMHOURS_RELAY_KEY` | The contract check and step 5 |
| Look up the Anthropic balance in its console. We cannot read it from here. Opus costs about $0.50 a run | Step 5 |
| Create a GitHub App, so that product repositories carry the harness's own name | Before Saturday |

## Decided by Claude, not yet confirmed by the user

Work goes on with these unless the user says otherwise.

| Choice | Why |
| --- | --- |
| Paid GLM is the backup of free GLM, at about a cent a build | Free GLM refused all 31 test calls (E006) |
| Builds start at low effort | The same checks passed for less (E008) |
| In discovery GLM asks and Neon writes the mold. GLM reads live messages | Asking cost a sixth as much on GLM, and code now keeps the checklist that GLM forgot (E010) |
| The mold is written by Neon's half-price service ("flex"), with the normal one as its backup | The same model. It answered every call we made, no slower (E010) |
| Build-stage Neon also prefers half-price "flex" (`google-ai-studio/flex`) with standard Google as fallback | Standard Neon hit the $0.50 ceiling one call early ($0.466); flex finished the full app for $0.275 ($0.160 Neon) (E011) |
| Opus 5.5 examiner runs at `output_config: {"effort": "low"}` with JSON-schema text output (not forced `tool_choice`) | Forced `tool_choice` returned 400 and default effort hit the token cap; `low` wrote 11 checks with 0 uncovered rules in 38 s for $0.180 (E012) |
| Shares of the $1: discovery $0.18, practice $0.04, judge $0.34, build $0.50 for each try, never more than the order has left | Measured: $0.12, $0.02, $0.25 and $0.38 (E014) |
| For a change, the examiner writes while the builder builds. For a first app it goes first | A change is urgent (E014) |
| A rule that no check covers does not stop a release. The release names it | One missing check should not cost the whole shift |
| When the rules leave a choice and the customer made none, the app offers and waits | Moving money nobody asked for is worse than one more message (E013) |
| A fix that ran out of money is kept and goes to the gate | It had finished its work, and we threw it away (E013) |

## Built, but not connected

- **The new instructions for cases that no rule settles have not been seen to work.** The one check we paid for was cut off (E014).
- **Signed https webhooks to the app are not handled.** Over the relay they are. Saturday's sandbox may need them.
- **GLM can write a huge first edit before R9 refuses it.** In E011 run 2, paid GLM spent 216 s and $0.086 writing 18,370 tokens on a `write` call that R9 then refused. Capping tier-0 `max_tokens` (or switching to Neon earlier once files are read) will save both ~$0.08 and ~3 minutes.
- **The examiner's and the builder's part of a change have never finished with real models.** Both ran once and were cut short (E014).
- **Saturday's sandbox may not allow Docker** inside our own container. Then the box becomes a separate system user with no network
  but a local gateway, as DESIGN choice 9 first planned. Plan step 9.

## Traps we already paid for

- **Look up how long earlier answers were before you set a limit.** We paid 8 cents for a reply that our own limit cut off (E014).
- **Replay before you pay.** `scripts/replay_shift.py` plays a shift with a kept app for a cent. A full run costs up to $0.91.
- **Check the check.** Read `checks/<product>/v1/runs/` before believing a failed check. In E013, four of five were not the app's fault (D26).
- **No `asyncio.TaskGroup` inside an open MCP client.** When one call fails, the client cancels the task it lives in (D28).
- **Do not edit code while `plant_bugs.py` runs.** It copies the files anew for every bug.
- **Pi ends with exit code 0 even when it failed.** Look at the last message's `stopReason` and at the commit.
- **Pi reads its shortening limit under the router's name,** not the real model's. Leave `router/settings.json` as it is.
- **Start a build with `--thinking low`.** The router keeps the level Pi was started with.
- **Run a reference answer against new checks first.** E008's checks had a wrong expected order until we did.
- **Docker on this Mac reaches the host** at `host.docker.internal`, except from an `--internal` network, which reaches only the
  containers on it. That is how the builder's box works.
- **A model asked to keep a checklist will not.** GLM never asked how success is measured, although its instructions said to do that
  first. Let code keep the list and hand over what is missing.
- **Cap every reply.** GLM once wrote 13,804 tokens where 800 were enough.
- **`store.py` has two new tables** (`questions`, `molds`). Old `harness.db` files get them when they are opened.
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

| Check | Result on 15 December, 22:40 EAT |
| --- | --- |
| `.venv/bin/python -m pytest` | 200 pass |
| `(cd router && node --test test/*.test.ts)` | 81 pass |
| `.venv/bin/python scripts/plant_bugs.py` | 238 planted bugs in the script. Run today for every file that changed: 146 of 153 caught. The other seven showed missing tests, and all are caught now |
| `python -m twin contract-check` | Passes over our mock of the relay |
| 3.6 and step 4 on the mock | **Not passed.** 28 of 46 tickets right, 2 unsafe payments, change not live (E014) |

**Money:** $7.22 of $9 is spent on OpenRouter, $1.78 is left. Anthropic: about $1.60 spent this week (E012 $0.63, E013 $0.47, E014 $0.52).
