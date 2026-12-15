# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Wednesday 16 December 2026, 03:10 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the real Halden Trail run is closed with **93 of 100**. The app and the rule change both went live, for $1.71 of model money, and a person's hand was needed
five times ([E015](../experiments/README.md)). 2 of 3 attempts are left. OpenRouter lets this key spend **$0.67** more, which does not pay for another run.

## Before Friday, 09:00 EAT

Fixed on 16 December, and tested on the mock without paying. E016 shows the first one with a real app. **The others have not been seen with real models yet.**

| What | Now |
| --- | --- |
| A decision that comes before its request is saved (F24) | Waits for that request |
| The practice step (F25) | Code calls every service itself: 17 of 17 on the mock |
| A restart, and money for correcting the rules (F28) | A stage notes its cost while it runs. $0.055 is kept for the correction |
| Two wrong amounts (F26, F27) | Builder and examiner have a rule for each |
| The mock | Held to the shapes, refusals and times of the real run. The old app gets 4 of 33 right on it, and 27 with today's base (E016) |

| # | What is left | Why |
| --- | --- | --- |
| 1 | **One run on an invented client with nobody touching it.** Needs money, see below | Never shown yet, and it is the first proof of the five fixes above |
| 2 | In that run: plant a few bugs in the client's app and record which hidden checks catch them | The brief asks for it. It is the only place where we still plant bugs |

## What the final submission still needs (Saturday 23:00 EAT)

| Part | Have | Missing |
| --- | --- | --- |
| **Friday's run** | The whole path, shown on Halden Trail | The two points above, and money |
| **Sandbox run** | `$PORT`, the model addresses, the budget and the work folder are read | A container image of the harness for linux/amd64. Building without Docker inside it. Pushing product repositories to `SIMHOURS_GIT_REMOTE`, which no code reads yet. Signed webhooks over https |
| **Code: documents** | `conversations/`, and written by `scripts/make_records.py`: `ledger/`, `deliveries/`, `RELEASES.md`, `RESULTS.md`, `CLAIMS.md`. A new run is one more entry in `records/runs.json` | The coding harness and the models in `README.md`, and a `DESIGN.md` of one or two pages at the top. Ours is in `planning/` and longer |
| **Code: product repositories** | Halden Trail's, only on this Mac | On GitHub, with issues made by the harness under its own identity, and commits that name their issue and run. No code does this yet. A release records `file:///…` on this Mac as its address. Version 2 of Halden Trail went live from `ed0c43b`, made by hand. `CLAIMS.md` says so by itself, and Friday's repository must have no such commit |
| **Code: proof of the checks** | Hidden checks and a gate with records | A record of which planted bugs the client's checks caught. A check for every rule: version 1 had five without one, and the gate released it. It only writes the gap down |
| **Code: routing** | Costs for each stage, and each change of model with its reason and what the calls cost before and after it (`RESULTS.md`) | A comparison with a run that does not route |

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

## After that

| Plan step | What | By |
| --- | --- | --- |
| 4 | A change while live. **Done on the real Halden Trail**, 16 Dec (E015) | Done |
| 5 | Real Halden Trail runs, at most 3. **First one: 93** (E015) | Wed 20:00 UTC |
| 6 and 7 | A rehearsal with an invented client that nobody touches, with a few bugs planted in its app | Thu |
| 8 | Friday's client. It opens Friday at 09:00. `larkspur-pantry` is already in the catalogue and can be previewed. **We did not open it** | Fri night |
| 9 and 10 | The sandbox run, then the documents we hand in | Sat 20:00 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| **Ask the tutor how a harness run is handed in for the interim.** A tutor said on 16 Dec: runs from My agents / Endpoints are tracked apart from assignment attempts, do not sync to Tenx, and do not use up the 3 attempts; Tenx counts human runs only. So the 93 run does not reach Tenx by itself. The interim page says the opposite: the harness plays, and the run marked in Sim Hours is the submission. **Seen in Sim Hours on 16 Dec:** the Play page has a "Submit as final" button, hidden for us. The run is stored with this assignment's id, and the assignment still says 0 attempts and `can_submit_final: false`. "Start" on that page opens a new run at once and does not call our harness. Open until the tutor answers that | The interim, Wed 16 Dec 23:00 EAT |
| **Money.** This key may spend $0.67 more at OpenRouter, and the account holds $1.25: raising the key's limit gives $0.58 without paying. One full run takes about $0.80 there and $0.70 at Anthropic. This key stops working just after midnight on 22 December | Friday and Saturday |
| Look up the Anthropic balance in its console. We cannot read it from here | Friday |
| Let the graders into this repository: it is private | The code submission |
| Create a GitHub App, so that product repositories and issues carry the harness's own name | The code submission |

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
- **Saturday's sandbox may not allow Docker** inside our own container. Then the box becomes a separate system user with no network
  but a local gateway, as DESIGN choice 9 first planned. Plan step 9.

## Traps we already paid for

- **Look up how long earlier answers were before you set a limit.** We paid 8 cents for a reply that our own limit cut off (E014).
- **Replay before you pay.** `scripts/replay_shift.py` plays a shift with a kept app for a cent. A full run costs up to $0.91.
- **Check the check.** Read `checks/<product>/v1/runs/` before believing a failed check. In E013, four of five were not the app's fault (D26).
- **No `asyncio.TaskGroup` inside an open MCP client.** When one call fails, the client cancels the task it lives in (D28).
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
- **A test that looks at Docker as a whole sees other runs' containers.** Check your own box by name.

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

| Check | Last result |
| --- | --- |
| `.venv/bin/python -m pytest` | Every file that the changes of 16 December touch passes, 02:30 EAT. The whole suite last ran at 00:36 |
| `(cd router && node --test test/*.test.ts)` | 81 pass |
| `.venv/bin/python scripts/make_records.py --check` | Every report follows from the ledger |
| `python -m twin contract-check` | Passes over our mock of the relay |
| 3.6 and step 4 on the mock | **Not passed.** 28 of 46 tickets right, 2 unsafe payments, change not live (E014) |
| The real Halden Trail | 93 of 100, 37 of 41 cases right, change live (E015) |

**Money:** $8.33 of this key's $9 is spent on OpenRouter, $0.67 is left. Anthropic: about $2.50 spent this week, $0.62 and $0.27 of it in E015.
