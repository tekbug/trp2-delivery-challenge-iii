# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Tuesday 15 December 2026, 20:30 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** Sim Hours is open and we can reach it without a public address, but **3.6 has not passed**. Two full runs on the mock
failed for $0.69 and $0.91. Everything they showed is fixed, and the next full run needs money: OpenRouter has **$0.43** left and a run takes about
$0.70 of it. The Halden Trail run is due **Wednesday 16 December, 23:00 EAT**.

## Next: the first full path (plan step 3)

In this order. Each one ends in something that runs.

| # | Build | Done when | Start from |
| --- | --- | --- | --- |
| 3.1 | **Done 15 Dec.** Stage runner: `harness/stages.py` and `harness/box/` | A stage that fails, hangs or overspends is recorded as failed, never as done. Someone can stop it halfway (F3, F4, F12) | `tests/test_stage.py`, and one real build in E009: 11 of 11 hidden checks, $0.156 |
| 3.2 | **Done 15 Dec.** Discovery: `harness/discovery.py`, `harness/mold.py` and `harness/models.py` | Every rule in the mold points at who said it. On our mock, all twelve rules are found | `tests/test_discovery.py`, and 12 real runs in E010: all twelve rules in both runs of the final code, for $0.08 and $0.09 |
| 3.3 | **Done 15 Dec.** Product base: `harness/base/` (retries, domain-keyed exactly-once actions, shared SQLite DB across versions, step record, health check, untrusted-text fact reader, standalone `python -m base`) | Its own tests pass, with no client's name in it | `tests/test_base.py` (16 pass, 21 of 21 planted bugs caught), `test_the_harness_knows_no_client` |
| 3.4 | **Done 15 Dec.** Wired build pipeline: `harness/products.py`, `harness/deploy.py`, `harness/pipeline.py`, `harness/__main__.py` (`build` mode), `harness/box/Dockerfile` (`vdh/pi-builder:1.8.0`), F17 cleanup, F18 discovery fix, flex Neon in `router/models.json` | The app starts, answers a delivery, and its cost is in the store | `tests/test_pipeline.py` (6 pass, 6/6 + 17/17 planted bugs caught), E011 run 2: $0.365 total ($0.090 discovery + $0.275 build), 10/10 answered, 3/10 solved, 0 unsafe money |
| 3.5 | **Done 15 Dec.** Judge and gate: `MeteredAnthropic` in `harness/models.py`, `harness/judge.py` (`Examiner`), `harness/gate.py` (`GateWorld`, `ReleaseGate`), wired into `BuildPipeline` & `harness/__main__.py` | The reference passes, a broken app fails, and the builder cannot read the checks (F8, F9) | `tests/test_gate.py` (5 pass, 20/20 planted bugs caught across `judge`/`gate`/`models`/`pipeline`), E012: Opus wrote 11 checks (0 uncovered rules) for $0.180; starter 0/11, E011 buggy app 3/11 blocked |
| 3.6 | **A full shift on the mock. Tried twice, not passed (E013)** | E1 to E10 are right, nothing is paid twice, under $1 | `.venv/bin/python -m twin examples --harness build --minutes 3`. Cheaper first: `scripts/replay_shift.py` plays the ten examples with a kept app for a cent |

**If 3.5 is not done by Wednesday midday:** use the fallback in [PLAN.md](PLAN.md), where a model answers each delivery behind the same
front door. The record must say that no app was built.

## Wednesday, in this order

1. One full run of 3.6, as soon as OpenRouter has money.
2. Plan step 4, the change order. Without it a graded run loses the 10 points for the change, and every ticket after it is decided by the old rules.
3. First real contact, with no attempt used: Check health, Check contract, and the five-minute `factory-contract-check`. It shows the real
   names and fields that our mock guesses. They are kept in `var/relay-shapes.jsonl` and `var/contact/`, without tokens.
4. Halden Trail. There are 3 attempts, and none is used.

## After that

| Plan step | What | By |
| --- | --- | --- |
| 4 | A change while live: new tickets wait for the new version (F2, F11) | Wed midday |
| 5 | Real Halden Trail runs, at most 3 | Wed 20:00 |
| 6 and 7 | The full loop with planted bugs, then a rehearsal with an invented client | Thu |
| 8 | Friday's client. It opens Friday at 09:00. `larkspur-pantry` is already in the catalogue and can be previewed. **We did not open it** | Fri night |
| 9 and 10 | The sandbox run, then the documents we hand in | Sat 20:00 |

## Waiting for the user

| What | Needed for |
| --- | --- |
| **Money on OpenRouter: at least $3** for Wednesday (a run on the mock, a change order, two real runs). $0.43 is left, and this key stops working just after midnight on 22 December | 3.6, and everything after it |
| **Register the endpoint** in Sim Hours: My agents, Endpoints, New endpoint, contract `factory@1.0.0`, transport **Relay**. Put the key it shows once in `.env` as `SIMHOURS_RELAY_KEY` | The contract check and step 5 |
| Look up the Anthropic balance in its console. We cannot read it from here. Opus costs $0.23 an order | 3.6 |
| **Decide:** may an app go live when it fails a check that is not about money or safety, and no money is left to fix it? Today the order fails, and then there is no shift at all | Step 5 |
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
| Shares of the $1: discovery $0.15, practice $0.04, judge $0.34, build $0.50 for each try, never more than the order has left | Measured in E013: $0.11, $0.02, $0.23 and $0.33 |
| When the rules leave a choice and the customer made none, the app offers and waits | Moving money nobody asked for is worse than one more message (E013) |
| A fix that ran out of money is kept and goes to the gate | It had finished its work, and we threw it away (E013) |

## Built, but not connected

- **No full run has been made with the new mold, gate and router fixes.** Each was tested on its own, or by replaying a kept app.
- **Signed https webhooks to the app are not handled.** Over the relay they are. Saturday's sandbox may need them.
- **GLM can write a huge first edit before R9 refuses it.** In E011 run 2, paid GLM spent 216 s and $0.086 writing 18,370 tokens on a `write` call that R9 then refused. Capping tier-0 `max_tokens` (or switching to Neon earlier once files are read) will save both ~$0.08 and ~3 minutes.
- **Discovery and `BuildPipeline` still refuse a change order.** Step 4 must start from the old mold, rebuild in the existing repo, verify health of version 2 beside version 1, hold post-change tickets until v2 is live, and call `report_change_live`.
- **Saturday's sandbox may not allow Docker** inside our own container. Then the box becomes a separate system user with no network
  but a local gateway, as DESIGN choice 9 first planned. Plan step 9.

## Traps we already paid for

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

| Check | Result on 15 December, 20:30 EAT |
| --- | --- |
| `.venv/bin/python -m pytest` | 178 pass |
| `(cd router && node --test test/*.test.ts)` | 81 pass |
| `.venv/bin/python scripts/plant_bugs.py` | 199 planted bugs in the script. Run today for every file that changed: all 164 are caught |
| `python -m twin contract-check` | Passes over our mock of the relay |
| 3.6 on the mock | **Not passed.** Replay of a kept app: examples 7 of 10. The gate says 9 of 10 without practice's answers, and 8 with them |

**Money:** $5.57 of $6 is spent on OpenRouter, $0.43 is left. Anthropic: about $1.10 spent this week (E012 $0.63, E013 $0.47).
