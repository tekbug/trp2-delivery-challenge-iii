# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Saturday 19 December 2026, 12:35 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the first Larkspur run went live with nobody touching it, but 16 of 42 graded cases were wrong because the practice copy was
empty and the judge and builder guessed how the services answer ([E027](../experiments/README.md)). The three-factory self-recursive loop
(Builder, Judge, and Repair) is now closed and verified offline at $0 model cost: multi-signal live repair (type/unit drift, 1-sample ungrounded
drift, live refusals, crashes, hand-over spikes, up to 2 repairs, restart-safe `bring_back`), `ungrounded.json` tagging, deterministic gate fault
triage, fail-fast red-first gating, set-based progress detection, $0.30 ring-fenced repair reserve, and black-box pre-release micro-mutation
self-strengthening (`tests/test_recursive_factories.py`).

| Next | Where |
| --- | --- |
| **1. The second Larkspur run, once Sim Hours answers again** | Start the harness (on the Mac, or the image: see the README), then the user presses Start |
| 2. Sandbox image built again from this commit (`sandbox/build.sh`), then the free contract check with `--sandbox` | Before Saturday 23:00 EAT |
| 3. Interview prep for the two Parrot interviews (Friday run, code) | `trp-interview-preps/week-2/` |
| 4. The mock learns the real shapes (`python -m twin.real`) | After the run |

## To fix before Friday

Seen in the run that nobody touched (E019). **All four are built** (17 December), and a paid rehearsal has tried 1, 2 and 3 with real models.

| # | What went wrong | The fix | Done when |
| --- | --- | --- | --- |
| 1 | **A wrong check blocks the release** (was F32). The change of E019 stopped at check `n7`, and the repairs used up the order's money | **Built 17 December.** Before a repair is paid for, the examiner looks again at each red check. It corrects the check, or tells the builder which rule was misread. No check is removed, and nothing goes live with a red one | Done on what we kept, for 24 cents in all ([E020](../experiments/README.md)): `n7` is corrected, the stopped version passes, and 5 checks that had caught a bug all stand |
| 2 | **Tickets wait for a change that has failed** (was F33). 16 of 40 got no work at all | **Built 17 December.** Every app can hand an item to a person undecided, and a hidden check tries it. When a change fails, the harness uses it for what waits. Why a person and not the old app: [DESIGN.md](DESIGN.md), choice 7h | Done on the mock: a whole shift in which the change fails leaves no item waiting, and no money moves by the old rules. The same with an app that models wrote: 11 of 11 tickets went to a person (E021) |
| 3 | **No app of ours had met a scheduled job** (was F31). Friday's client will probably have some ([what the guide says](../research/factory-contract-guide.md)) | **Built 17 December.** The ferry company has a weekly job. When one person names a job, code asks everyone what belongs in it | An app that the models built filed the right numbers once, though the job came twice ([E021](../experiments/README.md)) |
| 4 | **The mock forgot the run before.** `python -m twin.real` kept only the last run it read | **Done 17 December.** It adds to what it knows | Both real runs are in `twin/real.json`, with the three refusals that only the second one showed. The mock gives the same ones |

**A change in the middle of a shift works with tonight's harness** (E024): 42 of 42 tickets, live after 434 seconds, $0.75. **The first paid rehearsal** (E021): 31 of 31 tickets right, the job filed once, first version live after 10 minutes, $0.93 in models. No more before Friday's run.

## What the final submission needs (Saturday 23:00 EAT)

| Part | Ready | Still to do |
| --- | --- | --- |
| **Friday's run** | The whole path, rehearsed on a client in another trade. On the real Halden Trail the first version went live with no help (E019). The four fixes are built | The run itself, see below |
| **Sandbox run** | `vdh/harness:sandbox` builds with no Docker inside, uses the one model service and its budget, and pushes each release to the git remote | Read the limits, the registry and **which models the service offers** (F29) when the assignment opens. **Build the image again**, because it holds the code of 16 December. Push it. The user submits |
| **Code: product repositories** | `python -m harness.publish` makes the repository, its issues and its commits, each naming its issue and run | It needs a GitHub App, which only the user can create |
| **Code: documents** | README, DESIGN on two pages, and all reports by script | Friday's run as one more entry in `records/runs.json` |
| **Code: the checks** | Each version's planted bugs and what caught them, by `python -m harness.planted <product>` | The same for Friday's app |
| **Code: routing** | Each change of model with its reason and effect (`RESULTS.md`), and a small comparison with a run that does not route (E008) | Nothing more planned |

## Friday, step by step

1. Before 09:00: Mac plugged in and kept awake, Docker running, `git status` clean, no old harness running (`lsof -i :8080`).
2. `.venv/bin/python -m twin contract-check --harness contract-check`. Free, one minute.
3. `.venv/bin/python -m harness build 2>&1 | tee var/harness.log`. It connects to the relay and waits.
4. **The user** presses Start on the new scenario in Sim Hours.
5. Touch nothing. Watch `var/harness.log`. `touch var/STOP` stops the spending.
6. When the run has closed: `python -m twin.real` learns its shapes, add the run to `records/runs.json`, `python -m harness.planted <product>`, `python -m harness.publish`, `scripts/make_records.py`.
7. If it went badly and an attempt is left: fix what is general, replay for a cent, run again. Otherwise **the user** marks the run.
8. Saturday: push the image and submit it. Then the code.

## After the deliveries (the user's ideas)

| Idea | First question to settle |
| --- | --- |
| **A routed harness:** a different coding harness for each kind of task, where today only the models differ | Which of our tasks went wrong because of Pi and not because of the model? |
| **Gemini Decision 2 in place of Jev** as the engine that decides the route | Google names routing as one of its uses. It failed as a checker of rules here (E022), which is another job |
| Decision 2 for reading live messages | Would it have read TK-109 and TK-131 right? |
| Spend less, and Ember in place of GLM | What one ticket costs today |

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
| 5 | Real Halden Trail runs, at most 3. **93** (E015) and **80** with nobody touching it (E019) | Wed 20:00 UTC |
| 6 and 7 | A rehearsal with an invented client that nobody touches, with bugs planted in its app. **Done 16 Dec, twice** (E018). It had no scheduled jobs (F31) | Done |
| 8 | Friday's client. It opens Friday at 09:00. `larkspur-pantry` is already in the catalogue and can be previewed. **We did not open it** | Fri night |
| 9 and 10 | The sandbox run, then the documents we hand in | Sat 20:00 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| **Money.** $2.42 is left at OpenRouter (read from the service, 17 Dec 23:35, limit of the key $15). Friday's run needs about $1.20 there and $0.70 at Anthropic, so it pays for that and barely one more. How to spend less, and Ember in place of GLM, are for after the deliveries. This key stops working just after midnight on 22 December | Friday |
| Look up the Anthropic balance in its console. We cannot read it from here | Friday |
| Let the graders into this repository: it is private | The code submission |
| Create a GitHub App in an organisation (`prbyt` or `Learn-Remote`), so that product repositories and issues carry the harness's own name. Then `GITHUB_APP_ID`, `GITHUB_APP_KEY_FILE` and `GITHUB_OWNER` go into `.env`, and `python -m harness.publish` sends what is there | The code submission |

## Decided by Claude, not yet confirmed by the user

Work goes on with these unless the user says otherwise.

| Choice | Why |
| --- | --- |
| Free GLM comes first again, and the paid one is its backup. **The user's decision, 18 December** | Paid GLM read at $1.40 a million tokens, about what Neon costs ($1.50), so it saved nothing. Its one runaway reply (E025) is now capped at 8,000 tokens |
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

- **Publishing to GitHub** has run only against a fake GitHub, because there is no App yet.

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
| `.venv/bin/python -m pytest` (recursive, discovery, practice, base, gate, change, pipeline) | Updated 19 December: verified offline ($0) after closing F29, F36, F37, F39–F42 |
| `(cd router && node --test test/*.test.ts)` | 82 pass |
| `.venv/bin/python scripts/make_records.py --check` | Pending post-Friday run update |
| `python -m twin contract-check --harness contract-check` | 10 of 10 pass |
| A whole shift on the mock, with nobody touching it | **Passed** in the sandbox's image: 42 of 42, change live after 229 s, both releases in the git remote (E018) |
| The real Halden Trail | 93 of 100, 37 of 41 cases right, change live (E015) |

**Money:** $10.62 of this key's $12 is spent on OpenRouter, $1.38 is left. The first rehearsal of E018 took $1.15 of it, the second $1.05, and the planted bugs and the gate that ran again $0.07.
