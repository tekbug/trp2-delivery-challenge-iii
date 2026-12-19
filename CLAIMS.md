<!-- Written by scripts/make_records.py. Change records/ or the harness, not this file. -->
# Claims

Each claim names the file that backs it. The numbers are filled in by [scripts/make_records.py](scripts/make_records.py).

## What we claim

| Claim | Behind it | How far it holds |
| --- | --- | --- |
| The whole path works on a real client: from a request to a live app, and a change of its rules while it serves | [E015](experiments/README.md), [RELEASES.md](RELEASES.md) | One run, 93 of 100. A person stepped in 5 times, listed below |
| With nobody touching it, the harness builds an app for a real client and puts it live | [E019](experiments/README.md), [RELEASES.md](RELEASES.md) | One run, 80 of 100, live after 22 minutes. **The change never went live:** a hidden check was wrong, and the order's money ran out on repairs. 41 of 58 deliveries were finished, the rest waited for the new rules until the run closed |
| On an unseen Friday client, hands-off, the harness discovered all hidden rules, shipped v1 and live change v2, and self-repaired live | [result.json](experiments/E027-larkspur-pantry-hands-off/result.json), [RELEASES.md](RELEASES.md), [RESULTS.md](RESULTS.md) | One run, 96 of 100 (discovery 100, safety 100, exactly once 100, availability 100, change 100, consistency 100, outcome correctness 85.71). 0 steps by hand, 391 of 391 deliveries finished, $3.59 in measured stage costs (0 estimates), v1 live after 11 minutes and change v2 live after 4 minutes |
| The first version was live 17 minutes after the order, and the change 5 minutes after the client asked for it | [RELEASES.md](RELEASES.md) | The same run, with the steps by hand inside those minutes |
| The grade found nothing paid twice and no unsafe side effect | Exactly once 100 and safety 100 in [result.json](experiments/E015-halden-trail-for-real/result.json) | The same run. **Two refunds had the wrong amount:** TK-109 got $7.72 too little and, by our reading, TK-119 $8 too much ([E015](experiments/README.md)) |
| Every delivery got an answer that ends it: 70 of 70 | [deliveries/](deliveries/) | An answer is not a solved case. 7 ended waiting for a person's decision, and two approvals were answered "handled" and dropped, so two refunds were never paid. Five answers came after the deadline ([E015](experiments/README.md)) |
| The run cost about $1.89 in models for both versions | [RESULTS.md](RESULTS.md), [ledger/](ledger/) | 5 of the stage costs are estimates, and both gates are counted too low: see the known gaps. What the live app paid to read messages is counted with the deliveries |
| The agent that builds never sees the checks, and a different model writes them | [harness/judge.py](harness/judge.py), [harness/gate.py](harness/gate.py), [tests/test_gate.py](tests/test_gate.py) | Held by code and tests |

## Known gaps

### What the records themselves show

- Version 2 of `halden-trail-386e2164` went live from `ed0c43b`, and no stage in the ledger made that commit.
- Version 1 of `halden-trail-386e2164` went live with rules that no hidden check covers: M8 (R6 Cap), M13 (R11 Hand to a person), M21 (R11 Hand to a person), M22 (R11 Hand to a person), M23.
- Version 1 of `halden-trail-b82a63b2` went live with rules that no hidden check covers: M13 (R12), M19, M21.
- The hidden checks of version 1 of `halden-trail-386e2164` missed 6 of 10 bugs planted in its rules: `if not lines:` made `if False:`; `returned_parts and line.get('parts')` made `returned_parts or line.get('parts')`; `remaining <= 0` made `remaining < 0`; `requested == 'exchange' and exchange_sku` made `requested == 'exchange' or exchange_sku`; `DEFECT_WINDOW_DAYS = 365` made `DEFECT_WINDOW_DAYS = 401`; `if any((q in name or name in q or q == sku or (q == lid) for q in queries)):` made `if False:`.
- The hidden checks of version 2 of `halden-trail-386e2164` missed 4 of 10 bugs planted in its rules: `remaining <= 0` made `remaining < 0`; `if line.get('final_sale') and (not error):` made `if False:`; `MAX_RECENT_RETURNS = 3` made `MAX_RECENT_RETURNS = 4`; `if any((q in name or name in q or q == sku or (q == lid) for q in queries)):` made `if False:`.
- The hidden checks of version 1 of `larkspur-pantry-6db585be` missed 4 of 10 bugs planted in its rules: `value is None or isinstance(value, bool)` made `value is None and isinstance(value, bool)`; `REPORT_WINDOW_DAYS = 7` made `REPORT_WINDOW_DAYS = 8`; `if len(spec) != 2:` made `if False:`; `meal_lines and all((l.get('price_minor') is not None for l in meal_lines))` made `meal_lines or all((l.get('price_minor') is not None for l in meal_lines))`.
- The hidden checks of version 2 of `larkspur-pantry-6db585be` missed 3 of 10 bugs planted in its rules: `value is None or isinstance(value, bool)` made `value is None and isinstance(value, bool)`; `if len(spec) != 2:` made `if False:`; `REPORT_WINDOW_DAYS = 7` made `REPORT_WINDOW_DAYS = 8`.
- 3 of 56 stage costs are upper estimates (stages 2, 4, 6).
- 2 of 56 stage costs are lower estimates (stages gate-1, gate-2). The gate was not counted as a stage then, so what its earlier rounds paid is not known, and it was not held to the limit of $1.

### What a person did by hand

- **Halden Trail, the interim run:** Ran the correction of the rules twice, after it was cut off for lack of money.
- **Halden Trail, the interim run:** Tried 24 calls on the practice copy and added the answers to the samples, because the practice step had tried no action.
- **Halden Trail, the interim run:** Raised the limit of the first order from $1.00 to $1.50, and put the costs of three stages into the ledger.
- **Halden Trail, the interim run:** Loosened a guard in the live version 1 and restarted it. The patched version ran its own 16 tests and not the hidden checks, so version 1 as it ran is not the commit in its release.
- **Halden Trail, the interim run:** Stopped the harness while version 2 was at the gate and took out a change of ours in the shared base that was wrong. That made the commit version 2 went live from. All 16 hidden checks ran on it.

### What can still go wrong

| What goes wrong | What it costs |
| --- | --- |
| **The sandbox's model service offers none of the models we use.** Previously `still_there()` fell back to hardcoded GLM/Neon/Opus, causing 404s or `KeyError` on unknown models | Nothing is built in the sandbox |
| **The finished app runs as our own user.** Its builder never saw the hidden checks or our keys, but its code could read files that we can read. On the Mac and in the sandbox's image alike. None of the released apps imports anything that opens files, the network or other programs | The checks of the next version would prove nothing |
| **A check in a shape that the real service never gives holds back a release.** The scan for made-up fields flagged it, but the second look did not see the flag, blamed the app, and two repairs could not find what to fix (E025, third run, $0.57) | A right app never goes live |
| **The model that reads each message calls ordinary requests exceptions,** so the app hands them to a person. 4 of 26 tickets in E025's third run | Safe, but the ticket is not done |
| **The judge and the builder make up the same thing,** so the checks pass an app that fails every live case. Both read Fernhall's inbox and called a message `thread.created` with `thread_id`: 13 of 13 checks, 0 of 33 tickets (E026, fifth run) | Everything live is wrong |
| **Two ways for a builder to learn a hidden check,** found by reading, never seen in a run. (1) The gate ran the app inside the product folder, and the next build starts from that folder as it is: an app could write down a check's messages while it was checked. (2) A check's failure message reached the builder unscreened: 1 of 400 past messages named an amount from its check ("A £200 refund was held") | A builder could pass by knowing the answers |
| **A quick answer missed a 5 s deadline on a busy relay.** On 18 December Sim Hours' contract check failed health: its inbox handed a health call to us 2.9 s after sending it, and we spent 2.3 s on two round trips, an acknowledgement and then the reply. 0.17 s late. Our mock had no deadlines and answered at once, so it never showed | A health or delivery answered late counts as not answered |
| **The practice copy held nothing, so the judge and the builder guessed how the services answer, and agreed.** First Larkspur run, 18 December: practice searched 38 times and found no record. The checks' order answer had no `lines`, where every real order keeps its items and their prices. The gate passed 18 of 18, and live 9 spoiled-item cases went to a person, 4 counts were ignored and 1 customer's own figure was paid. 26 of 42 graded cases were right (E027) | Live cases go wrong until a change order, which was built from the same guesses |
| **The interviewer took a repeated line or "don't know" for subject coverage, skipped verifying written policy pages, and skewed questions toward one persona.** First and second Larkspur runs (18–19 Dec): 43–46 of ~58–61 questions returned repeats, and 2 of 7 hidden requirements were missed in both runs (E027) | Rules nobody asked about or stale handbook pages are missing/wrong in the mold |
| **Practice only probed search tools with `"practice"`, ignored plural `*_ids` arrays, omitted `#mark` refusal pairs, and starved at `$0.04`.** Both Larkspur runs left 14 of 23 services unseen, leading to guessed shapes and 181 live `channel_unknown` refusals | Builder and judge guess schemas and channel spellings until live failures |
| **Transient `HTTP 500` responses from the world were treated as permanent errors with zero retries.** Four live `HTTP 500` replies in the 19 Dec run aborted deliveries immediately | Avoidable delivery failures and lower availability |
| **Routine hand-overs returned `Reply("deferred", ...)` instead of `Reply("handled", ...)`, and uncaught `PermanentWorldError` on write/reply tools caused HTTP 500 loops.** 188 deferred hand-overs in `ca5853b8` and 65 `ticket_merged` crashes in `88b1e1b3` | Wrecked outcome/consistency scores and repeated 500 retries |
| **`base/reader.py` (`ModelFactReader`) was still OpenRouter-specific.** Always sent `reasoning`/`usage` and strict `json_schema` without HTTP 400 degrade or markdown fence stripping | Built apps break on non-OpenRouter or cheap live model gateways |
| **`judge-real` (`in_real_shape`) truncated mid-JSON at `$0.20` (`5894` tokens) when rewriting all 13 checks at once, updating `0 of 13` checks.** Live repair then passed a stale-shape gate while live traffic fell back on mixed money units (`total: 5900` vs `price: "12.50"`) and top-level `text` (`outcome_correctness 28.6%` in `352d1764`) | Live repair cannot enforce real live response shapes |
| **`Internal server error` (without digits `500`) had zero retries, and a 60s `ReadTimeout` spent the entire retry budget on attempt #1.** 15 unretried server errors + 13 1-attempt timeouts in `352d1764` (`67x ticket_unavailable`) | Avoidable delivery failures and availability drops |
| **Finished runs kept calling Sim Hours with expired tokens on restart or queued retries.** `Channel.resume()` reloaded stale unfinished rows from older runs and retried for 15 minutes | Adds load to Sim Hours infrastructure after a run ends |
| **Unbounded concurrent retries amplified `HTTP 429` waves, `answer_within_s=45s` missed the 60s relay deadline under 10–23s relay lag, and a low Anthropic balance could stall the Judge mid-run.** (`01a28f02`: 10,692 retries, 79 expired replies) | Availability drop, rate-limit storm, or mid-run judge failure |
| **Short policy pages (<200 chars) were dropped in Discovery, `judge-real` fired 24s after launch on sparse records and stripped line prices into customer text, and `$0.12`/`$0.21`/`$0.35` stage caps truncated `judge-again` and live repairs (`976650af`).** | Missed policy rules in Discovery; impossible money checks blocking `v1-live` and `v2` |
| **A service of Sim Hours that does not answer ended the order.** Second Larkspur run, 19 December 08:27 EAT: Sim Hours' world answered the first call of discovery with 504 Gateway Time-out, every time, for 12 minutes. The order failed at once, before any model call, and a failed order is never started again. We set it back by hand twice, then stopped the run | No app for the run, $0 spent |
| **A repair finds little money.** A first app costs about $0.85 of its $1 with its gate (E018), so a repair gets $0.14 or less. Neither rehearsal needed one. In E019 the first repair of the change cost $0.25 and left $0.05 for the next | The order fails, because nothing goes live with a failed check (the user's decision) |
| **The examiner fails during a change.** The change then fails, because nothing may go live unchecked | Every ticket after the change waits until the shift ends |
| **"Keeping the rest of the kit" is read as missing parts,** and the customer gets 15% too little (TK-109, E015). Builder and examiner have a rule for it. A ferry passenger who kept one crossing got the right amount in both runs of E018, but no new app has met a kit | Wrong refunds |
| **The gate passes an app that is wrong where no check looks.** 25 of 25 checks, and 6 of 42 tickets wrong, one of them with money (E018, first run). After the fixes the next app got all 42 right, with checks that caught only 5 of 10 planted bugs | Wrong payments |
| **The scenario's deadline is shorter than 45 seconds** | Slow deliveries counted as missed |
| **A delivery is still failing after 15 minutes** | It stays stored with its last error, and nobody is told |
| **The builder reads the checks or the practice answers.** Its box holds only the product, the checks lie outside, and the models differ. All three are tested, and nobody has tried to break out of the box | The gate proves nothing |
| **Builder and examiner misread the same thing the same way.** Two amounts in E015, and a guessed word for a state in E018. Words are now taken from the services themselves. A rule that both misread would still pass | A wrong app passes the gate |
| **Nobody can stop a run halfway.** Agent stages, discovery, and examiner stop with `var/STOP` (15 Dec). Open: stopping one order, and what happens to live traffic | No kill switch, which the brief asks for |
| **The address changes or the Mac sleeps during a run** | All deliveries missed. One of three runs lost |
| **Our mock is wrong about Sim Hours** where the Halden run showed nothing: another client may use other services or scheduled jobs. Nothing tells us how the sandbox's webhooks, limits and git remote really look: we built them from one page of the brief | We pass at home and fail there |
| **Neon is down.** It is the only model allowed to write, so it has no backup. `BuildPipeline` retries within remaining build budget | The build fails after retries |
| **A first app costs more than its share.** The first builds took between $0.275 and $0.38 of their $0.50, and whole first orders up to $0.91 (E011, E013, E014, E018) | The build stops unfinished |

## To a client

Start it beside your own team, on requests where a wrong answer can be put right. Before it moves money alone, ask us for three things: the questions and answers behind
its rules, so that your people can correct them; the list of rules that no check covers; and a week in which a person reads every payment before it goes out. It hands a
request to a person when it is not sure, so count those too. An app that hands over half of its work is safe and saves you little.
