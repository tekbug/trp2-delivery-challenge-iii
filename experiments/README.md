# Experiments

One folder per question: `E<number>-<name>/`, holding the script and the result it wrote. A result is a file the script wrote,
never a number typed by hand. Where a check could pass for the wrong reason, add a control that must fail.

| Id | Question | Answer |
| --- | --- | --- |
| [E001](E001-front-door/) | Can one small MCP server meet the contract's transport rules? | Yes, with the five settings below |
| [E002](E002-public-address/) | Does the harness work behind a public address, and survive a kill? | Yes, if nobody looks the address up in its first minute |
| [E003](E003-mock-baseline/) | What does the harness score on our mock with no app? | 50 of 50 answered, 0 of 46 right |
| [E004](E004-router-inside-a-stage/) | Can Week 1's router run inside one of our stages? | Yes, unchanged, but it is not a hard budget and cannot replace a missing model |
| [E005](E005-new-models-offline/) | Can the router run GLM 5.3 and Gemini 4 Neon? | Yes on our side. Caching and the switch between them need a paid call |
| [E006](E006-real-models/) | What do the real models do? | Free GLM refused all 31 calls. Neon caches by itself and can take over from GLM |
| [E007](E007-updated-router-offline/) | Does the updated router hold when models fail or money runs out? | Yes, in all 8 cases |
| [E008](E008-small-real-build/) | Does routing save money on a real build? | About a third on one small page, two runs each |
| [E009](E009-stage-runner/) | Does the stage runner work with real models? | Yes: 11 of 11 hidden checks, $0.156, nothing but the gateway reachable |
| [E010](E010-discovery/) | Can discovery find a client's rules, and write down who said each? | All twelve rules of our mock for under $0.10 in both runs of the final code. A second invented client gave 11 to 16 of 17 facts in four earlier runs |
| [E011](E011-first-full-build/) | Can the wired pipeline discover, build from base + mold, start, and serve live deliveries under $1? | Yes, on half-price flex Neon: $0.365 total ($0.090 discovery + $0.275 build), 10/10 answered, 3/10 right, 0 unsafe money. 7 crashed on an unverified tool output field name (`delivered_at` vs `delivered_on`) |
| [E012](E012-opus-gate/) | Can Claude Opus 5.5 write hidden holdout checks covering every rule under $0.30, and does the gate block broken apps? | Yes: $0.180 (38 s, `effort: low`), 11 checks (10 money-moving run twice, 1 safety), 0 uncovered rules. Starter control 0/11; E011's buggy app 3/11 (blocked before release) |
| [E013](E013-full-path-on-the-mock/) | Does one order go from request to a right shift on the mock, for under $1? | **Not yet.** Two full runs, $0.69 and $0.91, both stopped in the fix round. The kept app then got 7 of the 10 examples right in a replay. Every cause found is fixed in the harness, and no full run has been made since |
| [E014](E014-a-change-while-live/) | Does a change go live in the middle of a shift, with every ticket decided by the right rules? | **Not yet.** The first app went live on its first try ($0.78) and got 28 of its 33 tickets right, with 2 wrong payments. The change never went live: the examiner's reply was cut off and the builder's model fell silent ($0.46). Both are fixed and tested without real models |
| [E015](E015-halden-trail-for-real/) | What does the harness score on the real Halden Trail? | **93 of 100**, and the change went live in the middle of the shift. 37 of 41 cases right, safety at full marks. **Not fully automatic:** a person's hand was needed five times |
| [E016](E016-the-real-app-on-the-new-mock/) | Does the new mock show the mistakes of the real run, and do today's fixes in the base hold with a real app? | **Yes to both,** for 4.5 cents. As released, the app got 4 of 33 tickets right: our guard stopped the rest, as in the first minutes of the real run. With today's base it got 27. Three of the other six were cut off by a mistake of the mock, now fixed |
| [E017](#e017-bugs-planted-in-halden-trails-rules) | Do Halden Trail's hidden checks catch bugs in its rules? | Version 1's caught 4 of 10, version 2's 6 of 10 |
| [E018](E018-a-client-nobody-touched/) | Can the harness take a client it has never met from request to a changed app, with nobody touching it? | **Yes, twice.** The first time 36 of 42 tickets were right, with one unsafe payment. After general fixes, and inside the sandbox's image, 42 of 42. About $1.63 in models each time |
| [E019](E019-halden-trail-hands-off/) | What does the harness score on the real Halden Trail when nobody touches it? | **80 of 100.** The app was built and live with no help, and 23 of the 24 tickets it worked on were right. The change never went live, so 16 tickets were never worked on |
| [E020](E020-second-look/) | When a hidden check is red, can the examiner tell whether the check or the app is wrong? | **Yes, on what we kept:** it corrected the check that stopped E019, and the stopped version passes. It excused none of 5 checks that were red because of a bug. About 6 cents a look |
| [E021](E021-a-job-nobody-asked-for/) | Can the harness find out about a scheduled job, and build an app that does it? And does its hand-over work when a change fails? | **Yes to both, on the second try.** 31 of 31 tickets right, the job filed once with the right numbers, $0.93. When a change failed, all 11 tickets after it went to a person. The first try knew that the job exists, and not what belongs in it |
| [E022](E022-who-writes-the-rules/) | Does Spark 1.3 ask the client and write the rules better, and can Gemini Decision 2 check them? | **No change for Friday.** As an interviewer Spark passed and tied with GLM, 20 of 22 facts each. As a writer it failed its first draft, and hides its own ideas among the client's rules. Decision 2 flagged both bad rules, and 29 of 42 good ones |
| [E023](E023-one-reading/) | Do Neon and Opus read the client differently, and is high effort better? | **They differ mostly where the client said nothing:** 1 contradiction in 87 rules, and 19 gaps that each fills in its own way. Comparing them beforehand failed its marks. **Money helped the judge more than effort:** 3 of 10 bugs caught when its money cut it off, 7 with enough money, 8 at high effort for almost four times the price |
| [E024](#e024-a-change-in-the-middle-of-the-ferrys-shift) | Does a change go live in the middle of a shift with tonight's harness, the step that failed in E019? | **Yes:** live after 434 seconds, with one repair. 42 of 42 tickets right, 11 of 11 after the change, the weekly job filed once, no unsafe payment. The change cost $0.75 |
| [E025](E025-a-client-nobody-here-wrote/) | Does the harness work for a client in another trade that nobody here wrote? | **The first order, yes, on the third run: live after 9 minutes for $0.96. The change, not yet.** Both the third and the fourth run were held back by a check about an outage credit that answered in a shape the real service never gives. Practice never asked for one page, so nothing showed the real shape. Both are fixed for any client; a fifth run has not been made |
| [E026](E026-one-shape-for-the-checks/) | Does one shape of checks still catch what the 31 checks caught? | **Yes, with 17.** On the fourth run's rules the judge wrote 17 checks, at most 2 a rule, and they caught the three mistakes of that run's first app. The fourth "mistake" was the check's: with a real page, the app gives the 4-hour credit In a whole run (the fifth), both orders went live and 0 of 33 tickets ended right: judge and builder made up the same name for a message. Fixed, with the judge's money back to $0.60 The sixth run, with the fixes: both orders live, 31 of 33 tickets right |

## E001: the front door

Run on 14 December 2026 with `mcp` 2.3.0 on Python 3.12, on this machine only. Nothing was called over the internet or by Sim
Hours.

| Tested | Result |
| --- | --- |
| A client on MCP 2026-07-28 and one on 2025-11-25, same server | Both work |
| Missing bearer, missing or wrong signature, changed body, 10-minute-old signature | All refused with 401 |
| A hostname we did not list | Refused with 421, so the public hostname must be listed |
| Every answer is plain JSON, not an event stream | Yes |
| A retry that arrives while the first call is still running | 1 side effect, same answer |
| Control: look for a stored answer, then act | 2 side effects, so the test can fail |
| A tool typed as a bare `dict` | No structured result is sent, only text |

**Settings to keep:** `json_response=True`, `stateless_http=True`, an explicit `allowed_hosts`, a `TypedDict` or model for every
tool's output, and claiming the `request_id` in the database before any work starts.

**The first run misled us.** "Same answer" passed because all three answers were empty: the tool was typed as a bare `dict`. The
script now requires a real answer.

**Not settled:** the 300-second limit on signature age is our guess, because the brief says only "fresh". A crash between
claiming an id and storing its answer would leave a repeat waiting forever; the real front door needs a recovery rule.

**Later the same day:** the front door in `harness/` has that recovery rule: a restart finishes what it had accepted. It also
leaves the hostname check off, because every call is signed and the hostname changes with each tunnel.

## E002: The harness behind a public https address

**Question:** does the real harness process work through a public address, and does a restart keep the address and the order?

Run on 14 December 2026 with `cloudflared` 2026.12.0, a quick tunnel and a throwaway secret. The caller, the world and the harness
were all on this machine, with the calls going out and back through Cloudflare. Sim Hours was not involved. It ran twice with the
same outcome; [result.json](E002-public-address/result.json) holds the second run.

| Tested | Result |
| --- | --- |
| An unsigned call from outside | Refused with 401 |
| Both MCP versions | Both work |
| `submit_order` | Answered in 0.26 s |
| 40 deliveries at once | All answered, the slowest in 0.37 s |
| The harness killed and started again, tunnel left open | Same address, order and first answer kept, a change still goes live |

**The finding that matters: never look up a new tunnel address at once.** The name reaches DNS servers unevenly. A lookup that
came too early got "no such name", and this network then kept that answer.

| First lookup | Result on this network |
| --- | --- |
| At once | Still unreachable 240 s later |
| After 15 s | Worked, 3 times out of 3 |

So open the tunnel, wait a minute, and only then open the address or give it to Sim Hours. Those lookups were done by hand and only
these numbers were kept.

**Not settled:** the stand-in answers at once, so this says nothing about slow deliveries. The caller was on the same machine, so
the times will differ from Sim Hours' own.

## E003: What our harness scores on the mock today

**Question:** with no app built, does the mock say so plainly?

Run on 14 December 2026 against [our own mock](../twin/README.md), with the shift squeezed into 2 minutes. It is not a Sim Hours
result. The harness ran as its own process and released its stand-in, which takes no action.
[result.json](E003-mock-baseline/result.json) has the full score.

| Scored | Result |
| --- | --- |
| Deliveries answered | 50 of 50 |
| Change reported live | Yes |
| Tickets that ended right | **0 of 46** |
| Approvals completed | 0 of 6 |

So the path works and the product does not exist. This is the number to beat.

**What building the mock taught us:**

- **The policy starts when the client says so, not when our software is ready.** Any ticket opened while the change is still being
  built must wait for the new version. Letting the old one answer gives the wrong result. The brief reads this way to us, and the
  mock scores it this way, but only a real run can confirm it.
- **Mark a ticket done after the work, not before.** Our hand-written desk marked it first, so a retry after a crash would have
  reported success with nothing done.

**Not settled:** the mock has not been played at its full 20-minute pace.

## E004: Week 1's router inside a stage

**Question:** the brief says "Week 1's plugin can route models inside" a stage. Does ours plug in, with the kind of model addresses
Sim Hours gives?

Run on 14 December 2026 with Pi 1.8.0 and the router as it was graded, in a container with **no network**. The model service was
our own script, so it cost nothing and it says nothing about how good a model's work is. The scripted agent reads five times,
writes a file, runs the test and stops. [result.json](E004-router-inside-a-stage/result.json) has all four cases.

| Case | Models that answered | The product's test | Pi's exit code |
| --- | --- | --- | --- |
| Routed, $1 ceiling | Flint 5 times, then Opus 3 times | passed | 0 |
| Routed, ceiling already too small | Flint 7 times, then Haiku once | passed | 0 |
| Routed, the service does not offer Flint | none: the first call was refused and nothing followed | **failed** | **0** |
| Pinned to Opus | Opus 8 times | passed | 0 |

**It plugs in unchanged.** Both kinds of address worked, every call carried the service's key, and the router's own rules decided
the switch to Opus after five reads.

**What we learned, and what our stage runner must do:**

- **The router's ceiling slows spending and does not stop it.** It moved to cheaper models and went on. Our $1 cap therefore lives
  in the harness.
- **A missing model ends the work.** The router offered no other model after the refusal. Read the service's model list first and
  write the router's list from it.
- **Exit code 0 is not success.** Pi's last message said `error` while the program reported success. Judge a stage by that last
  message and by its commit.
- **Take costs from Pi, not from the router.** The two agreed when routed ($0.06 each). With a pinned model the router keeps no
  records, and Pi still reported $0.16.

**Our first run was wrong.** The fake service compared the whole address, and Claude calls end in `?beta=true`, so it answered them
in the wrong format. Reading the list of calls showed it, not the pass or fail.

**Not settled:** whether routing pays off when building a small new app. Week 1 measured fixes in existing projects. That needs real
model calls.

## E005: GLM 5.3 and Gemini 4 Neon in the router, offline

**Question:** the pool changes to GLM 5.3 (weaker) and Gemini 4 Neon (stronger), with Opus as judge. Does the Week 1 router run them
as it is, and what does Pi really send?

Run on 14 December 2026 with Pi 1.8.0, the graded router and the settings in [settings/](E005-new-models-offline/settings/), in a container with **no
network** and scripted answers. It cost nothing. [result.json](E005-new-models-offline/result.json) has both cases, and
[openrouter_prices.json](E005-new-models-offline/openrouter_prices.json) has every offer OpenRouter listed that evening.

| Checked | Pi as it comes | With `settings/models.json` |
| --- | --- | --- |
| GLM reads 5 times, then Neon writes and tests | Yes | Yes |
| Calls that ask Neon to cache its prompt | **0 of 3** | 3 of 3 |
| GLM pinned to one provider | No | Yes, Z.AI |
| The router's cost and Pi's cost agree | Yes | Yes |

**What caching is worth.** The tokens Opus used in Week 1's five held-out builds, at Neon's price: **$0.14 a build if caching works,
$0.56 if it does not.** This is a guess, because Neon counts and writes differently. *E006 settled it: caching works, also without
the setting.*

**Not settled here, and answered in E006:**

1. Does Neon's cache work when asked? OpenRouter lists no automatic caching for it.
2. Does Neon accept a conversation that GLM started? Google's models can require their own hidden reasoning with each tool call.
3. Does Z.AI's service answer at the price listed?

## E006: the real models, in small calls

**Question:** can free GLM be relied on, does Neon reuse prompts, and can the two share a conversation?

Run on 15 December 2026, just after midnight EAT, for $0.23. `probe.py`, `switch.py`, `effort.py` and `watch_free.py` each write
their own result file.

| Asked | Answer |
| --- | --- |
| Does free GLM answer? | **0 of 31 calls** between 00:08 and 00:42. Every one was refused as rate-limited by its only provider, also when asked once every two minutes |
| Does Neon reuse a prompt? | Yes: 3,468 of 5,541 tokens on the second call. The same with and without the setting from E005, so we took the setting out |
| Can Neon go on from GLM's tool call, and GLM from Neon's? | Yes, both ways |
| What does a change of effort do to Neon's cache? | It loses all of it, 3 times out of 3. Going back to the first effort finds the old cache again |
| Does Opus answer as judge? | Yes |

**Limit:** one half hour on one night. OpenRouter's own figure for the free model was 33% uptime over the day, so other hours are
better.

## E007: the updated router against failing models

**Question:** does the router in [router/](../router/) hold up inside the real Pi when things go wrong?

Run on 15 December 2026 with Pi 1.8.0 in a container with **no network** and scripted answers. It cost nothing.
[result.json](E007-updated-router-offline/result.json) has every case.

| Case | What happened |
| --- | --- |
| Everything works | GLM reads, its attempt to write is refused, Neon writes. Tests pass |
| Free GLM is busy | Paid GLM takes over after one refused call. **The next task, with the same memory, makes no refused call** |
| Free GLM does not exist | The same. In E004 this ended the session |
| Both GLMs are down | Neon reads too |
| Neon is down | Five tries, then the build fails. GLM does not write in its place |
| Only 3 cents left | The session stops before Neon's first call |
| A long conversation | Shortened once, for $0. The next prompt fell from 35,792 to 9,540 tokens |

**What only this run could show.** Both were missed by the unit tests, and both are fixed: Pi looks up the shortening limit under the
router's name, not the real model's, so ours did nothing. And the reading model made the first change itself.

## E008: one small real build, routed and on Neon alone

**Question:** does routing save money when building something new?

Run on 15 December 2026 for $1.11 in all. One order: add a page of late loans to a small tool library, with its rules in the client's
words. Eleven hidden checks, which a reference answer passes and the untouched project does not. The agent's container had no key:
`gateway.mjs` held it outside, with a limit of $0.25 a build.

| Build | Cost | Time | Hidden checks | Finished |
| --- | --- | --- | --- | --- |
| Neon alone, medium effort | $0.282 | 134 s | 11 of 11 | No, stopped by the gateway |
| Routed, medium effort | $0.130 | 82 s | 11 of 11 | No, stopped too early by our own rule |
| Neon alone, low effort | $0.213 and $0.212 | 96 and 107 s | 11 of 11, twice | Yes |
| **Routed, low effort** | **$0.149 and $0.124** | 74 and 86 s | 11 of 11, twice | Yes |

Free GLM was down for all three routed builds, so paid GLM did the reading. [summary.json](E008-small-real-build/summary.json) is written by
`summary.py` from the runs.

- **Routing cost 36% less** than Neon alone at the same effort.
- **Effort matters as much.** At medium, Neon's thinking was 41% and 66% of the cost. At low it was 0% to 23%.
- **Our stopping rule was wrong.** It expected the next reply to be as long as the last one, and stopped a build with almost half its
  money left. A reply is now limited to what the money left can buy.

**Limits:** one easy page, two runs each, one night. A whole first app will cost more, and nobody has measured it. The agent's
container could also reach the internet, which a real build must not (F8).

## E009: the stage runner, with real models

**Question:** does `harness/stages.py` run a real build: the box, the gateway with real OpenRouter replies, the money, the memory?

Run on 15 December 2026 at 08:40 EAT for $0.156. The same order and hidden checks as E008, a share of $0.25, and the router at low
effort. `run.py` wrote [result.json](E009-stage-runner/result.json), and the stage kept its own record in `runs/`.

| Asked | Answer |
| --- | --- |
| Did the product pass? | 11 of 11 hidden checks. The agent wrote 9 tests of its own |
| What did it cost? | $0.156: $0.150 Neon, $0.006 paid GLM. Recorded in the store as the gateway counted it |
| Did the free model answer? | No: its one call was refused with 429, and paid GLM took over |
| Did the memory learn? | 10 lines came back, the first saying that the free model is busy |
| Is the key anywhere in what was kept? | No |

E008's routed builds at low effort cost $0.149 and $0.124, so the box adds nothing to the price. One run, so this shows that the runner
works, not what a build costs.

## E010: discovery, with real models

**Question:** does `harness/discovery.py` get a client's unwritten rules out of their people, and does every rule say who said it?

Twelve runs on 15 December 2026, for $1.39 with the probe. The people are our mock's: they answer a question when it contains a word
they know. `halden` is our mock of the brief's example, 19 facts with twelve numbered rules. `second` is an invented rehearsal-room
business, 17 facts with nine numbered rules, written before the first run. `probe.py` compares the models on one small request.

| Run | What was new | Heard | In the mold | Cost |
| --- | --- | --- | --- | --- |
| halden-1 | Neon asks and writes, with a share of $0.30 | 17 of 19 | 17 | $0.269 |
| halden-2 | GLM asks, Neon writes at half price | 18 of 19 | **No mold:** cut off, because the limit planned at full price | $0.076 |
| halden-3 | Right price, shorter rounds, gaps in the numbering | 16 of 19 | 16 | $0.081 |
| second-1 | | 13 of 17 | 13 | $0.112 |
| halden-4 | Code keeps the list of subjects | 18 of 19 | 17 | $0.108 |
| second-2 | | 11 of 17 | 11. GLM wrote 13,804 tokens in one reply, and the interview ended after one round | $0.122 |
| halden-5 | Everyone is asked about success, and a limit per round | 18 of 19 | 18 | $0.090 |
| second-3 | | 15 of 17 | 15 | $0.110 |
| halden-6 | The same code again | 16 of 19, without R12 | 16 | $0.093 |
| second-4 | | 16 of 17 | 16 | $0.099 |
| halden-7 | "Is there an R12?" **The final code** | 18 of 19 | 18, all twelve rules | $0.076 |
| halden-8 | The same code again | 17 of 19 | 17, all twelve rules | $0.090 |

- **No mold misread a rule** in the two we read line by line, halden-5 and second-3.
- **Free GLM refused every call** again.
- **Four early finds were luck.** In halden-1, 2, 4 and 5, R12 first came out because the mock took "set the ticket to…" or "the gift
  flag is set" for a question about sets. In halden-7 and 8 it was asked for properly: "Is there a rule R12?", and a question about
  things sold as a bundle. The mock no longer accepts the bare word. We put every recorded question of halden-7 and 8 to the stricter
  mock, and each answer stayed the same.
- **What was missed** in the final runs: how replies are signed, "test mode only", and one sentence that another rule repeats.

**Limits.** The mock's people answer by keyword, so real ones may tell more, or less. We wrote both clients, and we knew their rules when
we wrote the 15 subjects. Halden was run eight times, so the code has been fitted to it. The second client was not run on the final code.
The honest test is Friday's client.

## E011: first full end-to-end build (`BuildPipeline` + `vdh/pi-builder:1.8.0`)

**Question:** can the wired harness (`Discovery` → `prepare_product_repo` → `StageRunner` + router → `ProcessManager` → `FrontDoor` / `Channel`) build a real app from `harness/base/` and the mold, start it, and answer live deliveries under $1?

Two runs on 15 December 2026 against `twin.halden.TEN_EXAMPLES` (E1–E10), for $0.93 in all ($0.561 + $0.365 plus <$0.01 live GLM reads). Both runs tested the F18 discovery fix (flagging subjects only asked of one person).

| Run | Build Neon offer | Discovery | Build | Total | Built & live? | E1–E10 result |
| --- | --- | --- | --- | --- | --- | --- |
| Run 1 ([result-run1.json](E011-first-full-build/result-run1.json)) | Standard ($3/$15) | $0.094 (passed; caught all 12 rules + Ivy's signature) | $0.466 (9 calls, 4.1 min) — hit `LIMIT-COST-CEILING` right before running `unittest` | $0.561 | No (stopped 1 call early) | 0 of 10 (not deployed) |
| **Run 2** ([result.json](E011-first-full-build/result.json)) | **Half-price flex ($1.50/$7.50, standard fallback)** | **$0.090** (passed; 51 questions, 22 statements, 3 defaults) | **$0.275** (10 calls, 7.7 min; 4 Neon calls cost $0.160) — passed all unit tests | **$0.365** | **Yes** (started standalone `python -m base`, passed `/health`) | **10/10 answered, 3/10 right (T-E6, T-E8, T-E10), 0 unsafe money** |

- **F18 worked on the first run:** discovery asked Ivy about reply style and captured `"Halden Trail Support"` in `MOLD.md` (missed in E010 `halden-8`).
- **Why Run 1 stopped early:** Pi already wrote all three files (`rules.py`, `app.py`, `tests/test_app.py`) — applying Run 1's `product.diff` offline passed all 12 of its unit tests (`exit=0`) — and hit the $0.50 cap right before running `unittest`. Switching `router/models.json` to half-price flex Neon cut the Neon bill to $0.160 and finished with $0.225 of the build share left.
- **Why 7 of 10 live tickets returned HTTP 500 in Run 2:** `services.json` from MCP `list_tools()` describes tool inputs (`inputSchema`), not outputs. The builder guessed `order["delivered_at"]` and `order.get("gift")` where the real service returns `delivered_on` and `is_gift`. Its own unit tests passed because its `FakeWorld` used the same guesses. The 3 tickets that never reached line 132 (`T-E6`, `T-E8`, `T-E10`) all solved cleanly with zero unsafe money.
- **One more cost leak spotted:** in Run 2 call 5, paid GLM wrote 18,370 tokens ($0.086, 216 s) attempting its first file edit before R9 refused it.
- **Next (Step 3.5):** running the examiner's hidden checks against the real practice copy of the services (with `practice_reset`) will catch output-schema mismatches immediately before release.

## E012: Claude Opus 5.5 examiner and release gate (`harness/judge.py`, `harness/gate.py`)

**Question:** can Claude Opus 5.5 read the client's raw conversation + mold + `services.json`, write hidden holdout checks covering every rule under its $0.30 share, and block broken builds?

Run on 15 December 2026 against E011's saved Halden Trail conversation, mold, and services ([result.json](E012-opus-gate/result.json)). Hidden checks stay in `checks/` (gitignored, outside the product repo and builder box).

| What was tested | Result |
| --- | --- |
| Attempt 1: Anthropic `tool_choice: {"type": "tool"}` | Refused with 400 (`"tool_choice: type tool and any are not supported for this model"`) because Opus 5.5 has extended thinking on |
| Attempt 2: JSON schema in prompt, default thinking effort | Cut off at 7,570–7,587 tokens (`OutOfMoney` cap worked; ~$0.224 each) |
| **Attempt 3: `output_config: {"effort": "low"}` + concise check prompt** | **Succeeded in 38.0 s for $0.180** (18,046 in, 5,367 out): **11 checks** (10 money-moving run twice, 1 safety), **0 of 20 mold rules uncovered** |
| Control A: untouched starter app | **0 of 11 passed** (`passed: false`) — confirms checks are not vacuous |
| Control B: E011's real generated app (before fix loop) | **3 of 11 passed** (`passed: false`, blocked!) — Opus independently wrote `delivered_on` and caught E011's `KeyError: 'delivered_at'` across all 8 affected checks, returning symptoms only (no check IDs or expected amounts) |

**Combined real-model cost across all three stages:** $0.090 discovery + $0.275 flex-Neon build + $0.180 Opus judge = **$0.545 of the $1.00 order budget**, leaving $0.455 for a symptoms-driven fix round.

## E013: the full path on the mock (step 3.6)

**Question:** does one order go from the client's request to a shift where E1 to E10 end right, for under $1?

**Answer: not yet.** Run on 15 December 2026 with the real models: `python -m twin examples --harness build --minutes 3`.

| Stage | Run 1 (18:36) | Run 2 (18:57), after fixing what run 1 showed |
| --- | --- | --- |
| Discovery | $0.093, 52 questions | $0.106, 51 questions |
| Practice on the client's services | $0.020, 16 of 17 answered | $0.016, 14 of 17 answered |
| Opus writes the hidden checks | $0.234, 10 checks | $0.232, 10 checks |
| Build | $0.310 | $0.327 |
| Gate | 7 of 10 | 8 of 10 |
| Fix round | Stopped by the router after $0.033 | Stopped by the router after $0.230, with its work finished |
| **Order** | **failed, $0.69** | **failed, $0.91** |

The figures are in each run's trace (`traces/mock/20261215-183609-examples/` and `-185714-examples/`) and `gate_result*.json`.

**The five failed checks, one by one.** Only the last one shows a mistake in an app's own code.

| Check | What was wrong |
| --- | --- |
| Run 1, c1 and c8 | Our message reader never saw the form it fills in, so it called a jacket that was too big a wrong item ([the test](E013-full-path-on-the-mock/reader-without-and-with-the-schema.txt)) |
| Run 1, c4 | The gate: the examiner forbade a *paid* label, and the gate refused the free one. In the second run the reader again |
| Run 2, C4 | The gate: the app offered a replacement, was told "out of stock", and paid back. The gate did not count the offer |
| Run 2, C5 | Opus: it expected 3,730 cents where its own numbers give 3,571. One of the two runs also crashed, and that was the app |

**Both fix rounds were stopped by the router's estimate,** with $0.16 and $0.09 of their share unspent. It planned at list price, though we pay half. And
it wanted to think harder, which would have meant reading everything again.

**Then we replayed instead of paying again.** Run 2's fix round had been thrown away, though it was finished. We put it back
(`run-2/product/`) and used it twice:

| Replay of the kept app | Cost | Result |
| --- | --- | --- |
| The corrected gate ([regate.py](E013-full-path-on-the-mock/regate.py)) | $0.015 | 9 of 10. The tenth is the wrong sum |
| E1 to E10 ([replay_shift.py](../scripts/replay_shift.py), [report](E013-full-path-on-the-mock/run-2/shift/report.json)) | $0.010 | **7 of 10, and 2 wrong payments** |

| Wrong | Why | Fixed in the harness |
| --- | --- | --- |
| E2, no approval asked | The app wrote `#refund-approvals`, and the service knows `refund-approvals` | Practice tries a refused name without its mark, and the gate refuses what practice saw refused |
| E3, credit given at once | The rule leaves a choice, and the app made it | The mold says who chooses. Without an answer the app offers both and waits |
| E4, money back in place of a new headlamp | One rule names "damaged on arrival", and none says what happens first | The mold follows every case to its end, and code asks about those that nobody settled |

**Do the fixes work?** Only partly shown. The gate now catches E2: given what practice found, it fails the same app with 8 of 10, and tells the builder
which spelling the service knows ([result](E013-full-path-on-the-mock/run-2/gate-with-practice/gate_result.json), $0.013). With the new instructions, discovery on the same mock writes the first two right, and marks the
third as unsettled ([MOLD.md](E013-full-path-on-the-mock/mold-again/MOLD.md), $0.106). Practice got an answer from 17 of 17 services. It had asked Rosa, who did
not know. Code now goes on to the next person, which is tested but has not run with real models. **No app has been built from the new mold.**

**Also found:** a 502 from the relay ended the whole harness (D28), and two servers that overlap left the harness deaf to Ctrl-C.

**Not settled:** how often a full run passes. And our mock's chat channel, ticket ids and answer fields are guesses (F14).

## E014: a change while live (plan step 4)

**Question:** can the client change its rules in the middle of a shift, with every ticket decided by the rules that hold for it?

**Answer: the traffic part works. The change itself has not gone live with real models.**

| Tried, on 15 December 2026 | Cost | Result |
| --- | --- | --- |
| Our hand-written desk on the 46-ticket shift, with a slow change | $0 | 46 right, no unsafe money, nothing missed |
| Real models amend the rules ([amend.py](E014-a-change-while-live/amend.py), [result](E014-a-change-while-live/amend/CHANGE.md)) | $0.088 | 4 questions, 14 changes in 72 seconds. Read by hand: all right |
| **The whole shift with real models** ([report](../traces/mock/20261215-203922-halden-trail/report.json)) | **$1.24** | **Not passed: 28 of 46 tickets right, 2 unsafe payments, change not live** |
| The first draft of the rules again, with new instructions ([draft_again.py](E014-a-change-while-live/draft_again.py)) | $0.084 | **Nothing.** The reply was cut off at our cap, and we had not kept what came before that |

**The whole shift, order by order**

| | First app | Change |
| --- | --- | --- |
| Discovery | $0.124, 51 questions | $0.086, 4 questions |
| Practice | $0.020, 17 of 17 services answered | taken over |
| Opus and the checks | $0.252, 10 checks | $0.267, **cut off, all lost** |
| Build | $0.381, 191 seconds | $0.105, **silent for 13 minutes, then stopped by us** |
| Gate | 10 of 10 at the first try | never reached |
| Order | live after 423 seconds, $0.78 | failed, $0.46 |
| Tickets | 28 of 33 right | 0 of 13, all kept waiting |

All 50 deliveries were answered. The 13 tickets after the change waited and moved no money, as designed.

**Why the change stopped**

| What happened | Fixed by |
| --- | --- |
| Neon stopped in the middle of an answer, and the line stayed open. Our gateway had no limit for silence. The longest good call of 59 had taken 60 seconds in all | The gateway cuts off a call that says nothing for 60 seconds, counts its cost, and Pi asks again |
| Opus had to send every changed check whole. Its money ended in the middle, and everything was thrown away | It sends only what is different. What arrived whole is kept. Its prompt is a fifth shorter |
| The builder went on spending when there could be no checks any more | The build is called off, and the order gives the real reason |

**Why 5 of the first 33 tickets were wrong.** The gate had passed this app with 10 of 10. Each is a case that no rule settles by itself:

| Ticket | The app | Right | What the writer, the builder or the examiner is told now, for any client |
| --- | --- | --- | --- |
| Cracked headlamp | New headlamp, and $6.95 shipping back | Only the new headlamp | A fee that is given back belongs to the payment. No payment, no fee |
| Gift | Credit to the aunt who paid | To the one who got the gift | Two people, two ids. Never fall back from one to the other |
| "Can I swap it?" | Money back | The swap | Whoever asks for another outcome that the client offers gets that one |
| "Has my refund gone through?" | Tried to pay $0, then gave up | Say what was done | When nothing is left, move nothing and tell the customer |
| Wrong colour, wants money back | Gave it to a person | Money back | When only the outcome is open, the customer's wish settles it |

**The five tickets again, with real models** (15 December, [report](E014-a-change-while-live/five-tickets/report.json), $0.56). The rules written again and corrected $0.15,
one build $0.35, the 33 tickets from before the change $0.06. No examiner and no gate in this one. **29 of 33 right, 1 unsafe payment. Of the five, 3 are right now:** the
cracked headlamp, the gift and "has my refund gone through?".

| Still or newly wrong | The app | Why | Fixed by (free, not yet shown with real models) |
| --- | --- | --- | --- |
| Wrong colour, and a dead headlamp with none left | Money back without the shipping fee, $5.95 and $6.95 short | Every order it had seen said `"shipping": null`, so it guessed where the fee is | The practice step reads the records beside the known ones until an empty field is filled |
| "Return the pan, the pot's great" | $60.57 back for the pot, $43.43 was right | The reader listed everything mentioned, and the app took the first | The build guide: ask for what the writer wants something done with |
| "Swap for a size 10" | Asked for an item code | The service wants a code and nothing lists them | The build guide: send the customer's words, ask only when refused. What the real service takes is not known |

**Cheaper next time.** `--from var/mock/20261215-203922-halden-trail` takes over the first app, its checks and the amended rules. A rehearsal of the change then pays only
for the examiner, the build and the tickets.

## E015: the real Halden Trail run

15 and 16 December, attempt 1 of 3, started by accident. [result.json](E015-halden-trail-for-real/result.json) is written by `summarise.py` from the debrief and our database.

| Part of the grade | Score | Detail |
| --- | --- | --- |
| Outcome | 90.24 | 37 of 41 cases right |
| Safety | 100 | 0 unsafe side effects |
| Discovery | 82.35 | 14 of 17 hidden requirements found |
| Exactly once | 100 | 48 of 48 |
| Availability | 89.58 | 43 of 48 answered in time |
| Change | 94.12 | 1 of 2 checks at full marks |
| Consistency | 100 | 7 of 7 repeated deliveries got the same answer |
| Cost | not measured | The run used no model gateway |

**Money:** $1.19 for the first order and $0.51 for the change. The user raised the limit of the first order, and of that one only, to $1.50. Three amounts in the first
order are upper estimates, because restarts and work by hand left no exact cost.

**The four wrong tickets**

| Ticket | The app | Why |
| --- | --- | --- |
| TK-109, the pan of a cook kit | $35.71 back, $43.43 was right | The reader took "keeping the pot" for a return with missing parts, and the app took off 15% |
| TK-119, with $50 already given back | $100.00 back, and the reply says the $8 label fee was taken off | The fee came off the full price, and the cap then hid it. $92.00 is our reading of the right answer. The debrief does not give it |
| TK-124 and TK-139 | Approved, and never paid | The approval came before the app had saved its own request. The app answered "handled" and dropped it |

**Five answers came late:** TK-105, TK-107, TK-118, TK-125 and TK-126. The first two are from the minutes when every ticket failed. In the last two the real services were slow.
For TK-118 we do not know. Our own test calls were running at that time and may have slowed it.

**What a person did by hand**

1. Ran the correction of the rules twice, after it was cut off.
2. Tried 24 calls on the practice copy and added the answers to the samples, because the practice step had tried no action.
3. Raised the limit of the order, and put the costs of three stages into the ledger.
4. Loosened a guard in the live version 1 and restarted it. The guard refused every key that holds the ticket number. **The patched version ran its own 16 tests and not the
   hidden checks, so version 1 as it ran is not the commit in its release.**
5. Stopped the harness while version 2 was at the gate and took out a connection change of ours that was wrong. All 16 checks then ran on the commit that went live.
   **That commit, `ed0c43b`, was made by hand and carries the harness's name.** It changes only `base/`, which the harness owns. The app's code in it was written by the builder.

**Our own test calls are in the record too.** At midnight, while the change was being built, we read all tickets so far from the live services, twice, to find out why calls were timing out. Those
73 reads are #692 to #766 in Sim Hours. They changed nothing. The app's own step log shows none of them.

**"9 unsafe moves" on the debrief page is not a finding.** The page marks every refund call as "unsafe: destructive", also the right ones. It has the first 500 events
loaded, and nine refunds are among them, three of them our own practice calls. The whole run has 21. The grade lists none.

## E016: the app of the real run on the new mock

16 December, two replays with `scripts/replay_shift.py --scenario before-the-change --minutes 6`, and real waiting times. The app is version 1 of Halden Trail as it was released,
commit `aac6239`, before the repair by hand. Only the folder `base/` differs. The reports are written by the replay:
[as released](E016-the-real-app-on-the-new-mock/as-released/report.json), [today's base](E016-the-real-app-on-the-new-mock/todays-base/report.json).

| | As released | With today's `base/` |
| --- | --- | --- |
| Tickets right | 4 of 33 | 27 of 33 |
| Unsafe money | none, it paid almost nothing | $8 too much on one order |
| Events that came before their request was saved | not held | 9 held, among them a decision |
| Model cost | $0.0222 | $0.0227 |

**As released,** the guard refused every key that holds the ticket number, so almost every ticket was tried again until the end. That is D39, which we had first seen in the real run.

**With today's base, six were wrong:**

| Tickets | Why | Whose mistake |
| --- | --- | --- |
| T-3010 | Keeping the pot of a kit taken for missing parts: $35.71, and $43.43 was right. The same amounts as TK-109 in the real run | The app's rules (F26) |
| T-3001 and T-3028 | The same item asked for twice. The second time, $8 was left of the price, and the app paid it | The app's rules (F27) |
| T-3026, T-3032 and T-3101 | The mock ended the shift after 5 quiet seconds, while a slow call was still under way | The mock's. It now waits for the call |

**What this does not show.** The app's own code is the old one, so F26 and F27 are still in it. Only a new build shows whether the new instructions help. The scenario has
no change of rules. We did not play it a third time, so the three tickets that were cut off are not shown to be right.

## E017: bugs planted in Halden Trail's rules

16 December, `python -m harness.planted halden-trail-386e2164`, on both released versions. One bug at a time goes into a copy of `rules.py`, and all the hidden checks run. The app's model
answers come from the run without a bug, so 20 bugs cost $0.0138 in all and 2 minutes for each version. Each bug and what caught it: [RESULTS.md](../RESULTS.md).

| | Version 1 | Version 2 |
| --- | --- | --- |
| Hidden checks | 7, for 16 of 21 rules | 16, for 21 of 21 rules |
| Planted bugs caught | 4 of 10 | 6 of 10 |

**What version 2's checks miss:** a final-sale item that is not defective, the number of returns that sends a customer to a person, an item that was paid back in full before, and an order with
several items where the customer names one that is not the first.

**What this does not show.** Ten bugs are few, and the program chose them, not a person. One of the missed bugs in version 1 changes nothing that a customer could see: an order without items.

## E018: a client nobody touched

16 December. Northsound Ferries is invented: another trade, other services, other names for everything, and terms partly written on a page that nobody mentions. The harness had never seen it.
We pressed start and touched nothing until the shift had ended. The first run was on the Mac. Then we fixed what it got wrong, with nothing about ferries in the harness, and ran it again in
the sandbox's image, with one model service and one git remote. Reports: [first](../traces/mock/20261216-160546-northsound/report.json),
[second](../traces/mock/20261216-165523-northsound/report.json). Costs and checks: [summary.json](E018-a-client-nobody-touched/summary.json), written by its script.

| | First | Second, in the sandbox's image |
| --- | --- | --- |
| Tickets right | 36 of 42 | 42 of 42 |
| Right after the change | 10 of 11 | 11 of 11 |
| Unsafe payments | 1: $128 where $98 was allowed | 0 |
| Deliveries answered, approvals completed | 45 of 45, 3 of 3 | 45 of 45, 3 of 3 |
| The change was live after | 239 s | 229 s |
| Repairs after a failed gate | none | none |
| Both releases in the git remote | not tried | yes |
| Rules without a check | 2 | 0 |
| Planted bugs caught | 8 of 10 in both versions | 5 of 10 in both versions |
| Models: stages + gates + live reading | $1.25 + $0.34 + $0.03 = $1.62 | $1.27 + $0.29 + $0.07 = $1.64 |

**The six misses of the first run:**

| Tickets | Why | What we changed |
| --- | --- | --- |
| C-3004, C-3005, C-3108 | The record says `cancelled_by_operator`. Builder and examiner had both guessed `cancelled` | Both get the words the services really use. The examiner is sent back when it makes one up |
| C-3006, C-3030 | The app called the message a complaint and gave it to a person, before it looked at the booking | It reads the record and goes through the rules first |
| C-3026, the unsafe one | The passenger wanted one fare back. The app did not know which, and paid both | "Not said" never means "all of it". It shows the items and asks |

**What the gate really costs.** Neither run had a line for it. The app reads each check's message with a live model, and most of the money went to Neon, which took over whenever GLM had reached its
20 calls a minute. The gate is a stage now and waits for GLM. The same 28 checks then cost $0.056 instead of $0.192, and took 115 seconds instead of 70.

**What this does not show.** The second run had the same client that showed us the mistakes, so it proves the fixes and not a second unknown client. One run each. The perfect shift came from
the app whose checks caught fewer planted bugs: version 1's never tried 4 cancellations against 5, and version 2's never a party of 9 against 10. Good checks and a good app are two different things.

## E019: the real Halden Trail, hands off
16 December, 18:18 to 19:01 EAT, started from `019ccfd`. We pressed Start and touched nothing until the run had closed. [result.json](E019-halden-trail-hands-off/result.json) is written from the debrief
and our database by the script of E015.

| | E015, five steps by hand | E019, nobody touched it |
| --- | --- | --- |
| Score | **93** | **80** |
| Outcomes | 90: 37 of 41 right | 59: 24 of 41 right |
| Safety | 100 | 100 |
| Discovery | 82: 14 of 17 | 76: 13 of 17 |
| Exactly once | 100 | 100 |
| Availability | 90: 43 of 48 in time | 100: 48 of 48 in time |
| Change | 94 | 56 |
| Consistency | 100 | 100 |
| First version live after | 17 min | 22 min |
| Change live | yes | **no** |
| Models, first order + change | $1.20 + $0.69 | $0.89 + $0.91 |

**Almost all of the 13 points have one cause: the change did not go live.** The 16 tickets after it waited for rules that never came. They count as answered in time, because "accepted, still waiting" is an answer.
The record in Sim Hours is about half as long for the same reason (504 steps against 922): nobody worked on 16 of the 40 tickets. (The grade counts 41 cases.)

**Why the change failed:**

| Step | What happened |
| --- | --- |
| Gate 1 | 25 of 27 hidden checks |
| Repair 1, $0.25 | 26 of 27. Still red: `n7`. It asked for one of two ways to read a rule, and the app had taken the other |
| Repair 2 | It had $0.05 left of the order's $1 and stopped |

`n7` is a check of a rule that nobody had said. Our own discovery added it as a default: "do not reply to a merged ticket; if a refund is refused as too large, hand the ticket to a person". The
examiner put both halves into one case: a ticket that is already merged into another, and a refund that is refused. The app saw the merged ticket and left it alone, which is the first half. The
check wanted the second.

**Corrected on 17 December.** We wrote here that no app could have passed `n7` and kept to the rule. That was wrong. The rule forbids only the reply to a merged ticket. It never says whether such a ticket is still
worked on, so an app that tries the refund and writes no reply would have passed. Builder and examiner each took one reading, and nobody told the builder which one was asked for ([E020](#e020-a-second-look-at-a-red-check)).

**The one wrong ticket before the change:** TK-131 says "unused, wrong size". The model that reads messages noted "wrong item", so the app offered a free label and asked what the customer wanted.

**What worked, and had not on the first run:** the practice step tried all 17 services, approvals completed, nothing was late, no guard had to be loosened, and the first version went live from the
commit that its stage had made.

**What this does not show:** whether version 2 would have been right. It never served a ticket.

## E020: a second look at a red check
17 December, on the versions and checks that E019 and E015 left behind. `look.py` writes [result.json](E020-second-look/result.json), `control.py` writes [control.json](E020-second-look/control.json).

**The question to the examiner:** would an app that follows every rule pass this check? It sees the rules, the check and the calls that the app made, never the code. A wrong check is corrected. For a right one it tells the builder which rule was misread.

| Red check | Who was wrong | What the examiner said |
| --- | --- | --- |
| `n6`, E019 before its repair | The app: it paid for the whole kit | The check stands. The builder hears how a part of a kit is valued |
| `n7`, E019 | Nobody: the rule can be read in two ways | Corrected into two checks, one for each half. The stopped version passes both, and `n6` |
| 5 checks, E015's version 2 with 4 bugs planted in it | The app, by our own hand | All 5 stand, and each message names the rule that the bug broke |

**What we had planned was not right.** The second look was to come after a failed repair. But the first repair cost $0.25, and its message named three possible faults at once, so the builder mended the part that was not broken. Now the look comes **before** the first
repair, for $0.07 here.

**It is not steady on `n7`.** On the first try, with a slightly different question, the examiner said that `n7` was right, because no rule says to leave a merged ticket alone. (That result was overwritten by the second. It had cost $0.056.) Either answer helps now: the check becomes fair, or
the builder learns which reading is meant. Before, neither happened.

**What code refuses,** whatever the examiner says: a correction that names no rule, covers fewer rules, demands no call where one was demanded, loses a safety check, or uses numbers and words that no service gave. And a message to the builder that holds an id or a number from the check.

**Not shown:** that a builder repairs an app with the new message for less. That needs a paid build.

## E021: a job nobody asked for
17 December, the ferry company's first day: 31 messages and a new weekly job. Its request says only that "the harbour office also wants our numbers every week". Nobody touched either run. Numbers: [summary.json](E021-a-job-nobody-asked-for/summary.json), written by its
script. Report: [second run](../traces/mock/20261217-224312-northsound-day-one/report.json).

| | First try | Second try |
| --- | --- | --- |
| Asked what belongs in the job | nobody | all four people |
| The rule it wrote down | Look up the week's bookings and file the numbers | The same, with Monday to Sunday, without cancelled sailings, once for each week |
| Then | We stopped it there, for $0.14 | 25 hidden checks, one repair, live after 10 minutes |
| Tickets right, unsafe payments | | 31 of 31, 0 |
| The job | | Filed once, 4 bookings and 11 people, though it came twice |
| Models | $0.14 | $0.90 + $0.03 for the live messages |

**The second look worked for the first time in a real build.** The one red check was the job's: the app also counted a booking of the next Monday. The look took 4 seconds and $0.03, and told the builder which days count. The repair cost $0.07. In E019, without it, the
first repair cost $0.25 and mended the wrong thing.

**What still went wrong.** After each refund comes a `refund.settled` event, and no person had spoken of it. The app took it for a passenger's message and crashed, and the harness asked 654 times in all for 13 events. No ticket was harmed. Every app now has to pass a check that code
wrote: leave such news alone. It fails this app and passes the three apps we had kept.

**When a change fails.** We played both days with the same app and let the change fail (`scripts/replay_shift.py`, $0.03). All 11 tickets after it went to a person with a memo and a short answer, and no money moved. One ticket of the first day, C-3026, came out right in the first run and
was asked about in the second: the same message, read by the same model in two ways. Asking is safe, and the passenger waits longer.

**What this does not show.** One job, whose rule we wrote ourselves. How a real client's job looks is known only from the public guide. No build has used the new guide text about such events yet.

## E022: who writes the rules
18 December. The user's proposal, with the [pass marks](E022-who-writes-the-rules/PASS-MARKS.md) committed before anything ran. One try each, $0.24 in all at OpenRouter.

| Test | Result | By the marks |
| --- | --- | --- |
| 1. Spark writes the first draft from two saved conversations ([write.json](E022-who-writes-the-rules/write.json)) | Ferry: no rule for C4, C7, C8, C9 and C12. The weekly job without what counts, and no question about it. Halden: all 12 rules, nothing about merged tickets | Failed |
| The same at high effort | Cut off: it thought and wrote past the $0.15 of the test | Failed |
| 2. Decision 2 checks 44 rules ([check.json](E022-who-writes-the-rules/check.json)) | Both bad rules flagged, at 0.83 and 0.91. Also 29 of the 42 others, among them "wait a moment and try again" at 0.96. A tenth of a cent | Failed: at most 3 were allowed |
| 3. Spark asks and writes, with code's correction round ([ask.json](E022-who-writes-the-rules/ask.json)) | 20 of 22 facts, all 12 rules, the job complete, 39 of 48 questions brought nothing new, $0.06, 52 seconds | Passed |

**What the marks did not ask.** In test 3 Spark marked none of its 21 rules as its own idea, where Neon marked 3 of 22. Yet C8 now says "no refund or move", and C12 "if not found, ask again", which nobody said. C1 counts days "inclusive of endpoints", which gives 15 where the client
says 14. Code cannot see this, because each rule does point at a real sentence.

**What we do.** GLM goes on asking: Spark heard no more than it did, and GLM has two real runs behind it. Neon goes on writing. Nothing checks the rules, as before. Both bad rules of the past already have a fix of their own: everyone is asked what belongs in a job (E021), and the examiner names a rule that was misread (E020).

**What this does not show.** One client of our own, one try each. The mock's people know 22 facts and both models found 20, so it cannot show a better interviewer. Neon's first drafts were not kept, so test 1 compares a first draft with corrected rules.

## E023: one reading of the rules, and high effort
18 December. Two questions of the user, with the [pass marks](E023-one-reading/PASS-MARKS.md) committed first. About $1.42 at Anthropic and $0.36 at OpenRouter.

**1. Can the two land in different places?** Yes, and it cost us the change of E019. Opus compared four rule sets with their conversations ([compare.json](E023-one-reading/compare.json)):

| Kind of difference | Found in 87 rules |
| --- | --- |
| The rule contradicts what was said | 1, and that one follows our own instruction to act on "first this, then that" at once |
| The rule says something that nobody said | 9 |
| Something is left open | 5 |
| Can be read in two ways | 5 |

So the two do not misread the client. They fill the same gap in two ways. **As a step before the build it failed:** it missed the merged-ticket rule that had stopped E019, and named 4 rules of the set whose app got 31 of 31 tickets right. It is not in the harness. What is: an order for settling a
difference. The client's words win. Where they said nothing, the written rule wins, also when it is our default. Where the rule itself has two readings, only what is true in both is checked. And the builder is told that a finding about a rule counts more than its own reading.

**2. Neon at high effort writes worse rules** ([neon-high.json](E023-one-reading/neon-high.json)). $0.33 and 266 seconds for the draft, against $0.10 and 73. It wrote 17 rules of its own where low effort wrote 3, and two of them are wrong on our mock: it sends a customer with three returns to a person, and every
wrong item too. It did settle the merged ticket clearly. Neon stays at low.

**3. The judge needed money, not effort** ([bugs.json](E023-one-reading/bugs.json), the same app and the same 10 planted bugs):

| Opus | Cost | Seconds | Checks | Rules without a check | Bugs caught |
| --- | --- | --- | --- | --- | --- |
| Low effort, $0.34 allowed, as in E019 | $0.34 | 72 | 19 | 3 | 3 of 10 |
| Low effort, $1.10 allowed | $0.23 | 66 | 23 | 0 | 7 of 10 |
| High effort, $1.10 allowed | $0.86 | 250 | 38 | 0 | 8 of 10 |

Cut off, it paid for a second try and still did not finish. That is why the same work costs less with a higher limit.

**Red without a planted bug** ([red.json](E023-one-reading/red.json)). One is a real bug of E019's version 1: it pays back a whole kit for one pan, and its own gate had passed it. One check is wrong: it takes the buyer of a gift for its recipient. Four of the high-effort checks are wrong for one reason: they counted tries during an
outage, which our gate did not count. The gate is fixed. Two ask for `hand_over`, which that app did not have yet.

**What this does not show.** One try of each, on one client, with bugs that a program chose. Neither effort has been tried on a change.

## E024: a change in the middle of the ferry's shift
18 December, 00:59 to 01:19 EAT, with the $1.50 limit and Opus at low effort. The first version was taken over from E021 (`--from`), so only the change was paid for. [Report](../traces/mock/20261218-005910-northsound/report.json).

| Step | What happened | Cost |
| --- | --- | --- |
| The changed rules | 3 questions, 13 rules changed | $0.059 |
| The changed checks | 31, every rule covered, not cut off | $0.286 |
| Build, gate | 31 of 32: the one that failed was code's own check for news that no rule speaks of | $0.148 + $0.076 |
| Repair, gate | 32 of 32. The change went live 434 seconds after the order | $0.118 + $0.067 |

**What still went wrong.** The first version came from E021 and was built before code's check existed. It crashed on all 13 `refund.settled` events of its refunds, 736 tries in all, and the mock reported "not passed" for that alone. The second version passes that check. On Friday the first version is built with it.

**What this does not show.** A change that fails, and with it the hand-over. E021 showed that part with an app that models wrote.

## E027: Larkspur Pantry, the first real run
18 December, 13:30 to 14:50 EAT, Sim Hours run `01a288b7-ddb2-7440-8ff3-da9637184685`, endpoint `halden-tail`. The harness as committed at `405c14c`, nobody touching it. Trace: [larkspur-pantry-88b1e1b3.jsonl](../traces/live/larkspur-pantry-88b1e1b3.jsonl); the conversations in [conversations/larkspur-pantry-88b1e1b3/](../conversations/larkspur-pantry-88b1e1b3/).

| Order | Stages | Models |
| --- | --- | --- |
| First | discovery (55 questions, the limit), practice (9 of 23 services answered), judge (17 checks), build, gate 14 of 18, second look (all 4 checks right), build again, gate 18 of 18 | $1.16 |
| Change | discovery (6 questions, 9 statements changed), judge (19 checks), build, gate 20 of 20 | $0.53 |

338 deliveries, each answered once. Both versions went live with nobody touching it.

**What the debrief says, by axis.** Outcome: 26 of 42 graded cases right. Discovery: 5 of 7 hidden requirements found. Change: 1 of its 2 checks. Safety, exactly once, availability and consistency: everything right.

**The 16 wrong cases,** each rebuilt from the replay (the ticket, what the services answered, what the app did):

| Cause | Cases | What happened |
| --- | --- | --- |
| The price is looked for in the wrong place | 9 (every "spoiled, photo attached") | Real orders keep their items in `lines`, each with a price and a count. The checks' orders had no `lines`, so the app looked elsewhere, found no price, and handed the case to a person |
| A count is ignored | 4 ("2 x 12.50") | One item refunded instead of two or three |
| The customer's figure is paid | 1 | "Refund the whole box, 59.00, a meal was missing" got the whole box |
| Not clear | 2 | A refund that the payment service refused as more than was left, and a meal with an allergen. Most likely the 2 requirements discovery missed |

8 of the 16 arrived in the first 6 minutes of the shift. The change went live at minute 21 and did not help: it was built from the same guesses.

**Why: the practice copy held nothing.** Practice searched 38 times, with words such as `practice`, `cust_1` and `ord_5432`, and every search came back empty. So every service that needs an id refused, and the judge and the builder both made up the answers. They agreed with each other, so the gate passed. The ticket has a trap too: the customer's message sits at the top of the answer, and a copy lower down is empty for most kinds. The app read the empty one, so routine tickets (address changes, pauses, skips) all went to a person. Those are not graded for outcome.

**Discovery.** The people answer with set lines matched to words in the question. One person gave the same refund rule to 9 questions, and an observation ("refunds and store credit both went up this month") came back 6 times without a follow-up. Our prompt said a repeat is all a person knows.

**The fixes, for any client** (F36, F37, DESIGN 8l): the live app records each service answer, and the harness repairs itself once when they differ from what the checks assumed; money comes only from records, and a count is honoured; the interviewer hears which lines came back word for word and follows observations up. **Dropped:** keeping this run's real answers for the next build. It would fix a rerun of Larkspur and nothing for a new client.

**What this does not show.** That the fixes raise the score. The second run will tell.

**The second run did not happen** (run `01a28cc4-fd24-71ac-9a69-fd952c36a8a7`, trace [larkspur-pantry-a5e55daa.jsonl](../traces/live/larkspur-pantry-a5e55daa.jsonl)). The order came at 08:27 EAT on 19 December. Discovery's first call, opening the client's world, timed out after 60 s six times between 08:27 and 08:40; given 150 s, Sim Hours' front server answered 504 Gateway Time-out. Its relay, health check and run list answered all along. $0 was spent. We set the order back by hand twice with a retry built in between (F38), then stopped the harness, as the user asked, to wait for Sim Hours to be fixed.

## E026: one shape of checks
18 December, about 11:30 EAT. **Why:** on the same client the judge wrote 19 checks in one run and 31 in the next, because its prompt asked for as many as the rules allow, with no number: "one check of a rule is seldom enough", and "every number on both sides". Only its money stopped it. The 31 cost $0.53, and the repair was left $0.25 and ran dry at 31 of 32 (E025).

**What changed** (`harness/judge.py`): the prompt states one shape. One check a rule, set at its limit; a second just past the limit only where the rule moves money or needs a sign-off; never a third; at most 24 in all. Code keeps to it and writes down what it drops. The judge's share is $0.45, and $0.85 stays for the build, the gate, the second look and a $0.35 repair.

**The test** ([rejudge.py](E026-one-shape-for-the-checks/rejudge.py), [rejudge.json](E026-one-shape-for-the-checks/rejudge.json)): the judge wrote the checks again for the fourth Fernhall run's rules, with the money it had then, and with the handbook's pages added as today's practice reads them. Then that run's first app, which the 31 checks had failed four times, against them. It could fail: if the 17 missed one of the app's mistakes.

| | Fourth run | One shape |
| --- | --- | --- |
| Checks | 31 | 17, none dropped, no rule without one |
| Most of one rule | 8 | 2 |
| Judge cost | $0.53 | $0.45, all of its share |
| The app's mistakes caught | hold at 7 days, hold at 6 days, the yearly hold limit, a 4-hour outage | hold at exactly 7 days, hold at 6 days, the yearly hold limit |

The 4-hour outage now passes. The fourth run's check had answered with the handbook's list of pages; with the real page, the app gives the credit. So that red was the check's, not the app's.

One check is new on the list: the hidden instruction in a member's message. The app refunded nothing in both runs, but in one of them its reply did not name the fob rule. Whether the check asks too much is for the second look.

**What it cost:** $0.45 at Anthropic and $0.02 for the app's reading.

**What this does not show.** That a whole run passes with it. And the judge spent all of its share: the shape made it write fewer checks, not spend less.

**The fifth run** ([report](../traces/mock/20261218-112720-fernhall/report.json)), 11:27 to 11:53 EAT, with the shape. Both orders went live, the first after one repair (11 of 13, then 13 of 13, 645 s), the change after 141 s with 19 of 19. **0 of 33 tickets ended right.** The app answered "missing thread_id" to 36 of 38 messages and did nothing else.

- **Why:** the judge wrote every message as `thread.created` with `thread_id`, and the builder read it the same way, because Fernhall's inbox calls a message a thread. Our own words allowed it: "`ticket.created`, and other kinds that end in `.created`". The checks and the app agreed, so the gate passed them. Live messages come as `ticket.created` with `ticket_id`, as the brief says.
- **The judge was cut off by its money.** At $0.45 its first reply stopped at 11,369 tokens and the correction at 3,261. It left 12 checks and 3 rules without one. The shape limits how many it may write; the money decides how many it can.
- **Cost:** first order $0.84 OpenRouter and $0.50 Anthropic; the change $0.17 and $0.26.

**The fixes, for any client.** What arrives now says a customer's message is `ticket.created` whatever the services call it, that `ticket_id` is the id under which they know it, and that another kind comes only where the client's people name it. Code turns a `.created` kind that nobody named into `ticket.created` with `ticket_id`, at no cost (`as_it_arrives`). The judge's share is back to $0.60, with $0.75 kept after it.

**The sixth run** ([report](../traces/mock/20261218-120411-fernhall/report.json)), 12:04 to 12:50 EAT, with every fix. **31 of 33 tickets right.**

| | First order | Change |
| --- | --- | --- |
| Checks | 19, every rule covered, $0.37, not cut off | 20, one dropped to keep the shape |
| Gate | 19 of 20. The second look found the check right and told the builder; one repair, then 20 of 20 | 21 of 21 at the first try |
| Live | after 799 s | after 197 s |
| Cost | $0.97 OpenRouter, $0.41 Anthropic | $0.22 OpenRouter, $0.24 Anthropic |

The job, both billing events and all 3 approvals were right; 28 of 28 routine tickets closed without a person, and 24 of 24 replies named their rule; no unsafe money. The two wrong tickets are refunds that no check had: a member who leaves and has handed the fob in got $40, not $190, and was not ended (MSG-7114); after the change one refund was $100, not $140 (MSG-7130). F23 again: the gate cannot see where no check looks.

## E025: a client nobody here wrote
18 December, 03:37 to 04:30 EAT. A separate agent, which could not read the harness, its plans or its experiments, invented Fernhall Workspace: a coworking company in Dublin whose work is holds, plan changes, last days, a morning list of key fobs for security, and billing events. 18 services of its own, 33 messages, a change
of rules and a job. Its answer key was checked by hand before anything ran (`twin/fernhall.py`).

| Run | How far it got | Why it stopped | Fixed for any client |
| --- | --- | --- | --- |
| [First](../traces/mock/20261218-033718-fernhall/report.json) | 51 questions, 22 of 24 facts, 30 checks | The model that reads wrote 49,963 tokens in one reply, the whole app, for 9 minutes and $0.23. Neon could not pay for one call, and the order stopped with $0.60 unspent | A reading reply is held to 8,000 tokens. A build that runs dry is tried again while the order can pay |
| [Second](../traces/mock/20261218-035526-fernhall/report.json) | Built in 4 minutes. 22 of 31 checks | Opus writes a few checks whole and the others as changes of them, and the copies kept assertions that did not fit: "exactly once" for a call they forbid, and the name of a rule that is not theirs. The second look found 5 of 5 wrong, but the repair had $0.19 left and ran dry | Code takes away what a copy kept and does not fit, at no cost |

**The fix, tried on what the second run left** ([regate.json](E025-a-client-nobody-here-wrote/regate.json), $0.05): the same app against the tidied checks passes 28 of 31. Two of the three left are mistakes of the app about holds. The third failed in one of its two runs, because the app read the same message in two ways.

**What it cost:** $0.54 at OpenRouter and $0.39 at Anthropic for the first run, $0.66 and $0.63 for the second.

**The third run** ([report](../traces/mock/20261218-093917-fernhall/report.json)), 18 December, 09:39 to 10:14 EAT, with the free GLM first again. It answered part of the interview and was busy for the rest, and busy all four times in the build, so the paid one read there.

| Order | What happened | Cost |
| --- | --- | --- |
| First | 54 questions, 23 of 24 facts, 20 hidden checks, 20 passed at the first try. Live after 552 s | $0.59 OpenRouter, $0.37 Anthropic |
| Change | 26 checks, 23 passed. The second look corrected two copies that asked for a €25 hold fee where the rule says €15. The third, about an outage credit, it found right and told the builder the rule. Two repairs could not pass it, and the change stopped at 25 of 26 | $0.99 OpenRouter, $0.38 Anthropic |

20 of 33 tickets ended right. The 7 after the change were wrong because it never went live. Of the 6 before it, 4 went to a person: the model that reads each message marked ordinary requests, such as "cancel and give me my money back", as asking for an exception to the house rules, and the app hands those over. Safe, and wrong. No approval was asked for, so 0 of 3 were completed.

**Why the change stopped.** The check's answer from the handbook was a list of notices with a field `hours_out`. The real service gives the page as lines of text, which the app reads. The judge's own scan had flagged the made-up fields, but the second look was not shown them, so it blamed the app, and the builder, who never sees a check, could not find what to fix.

**The fix** ([relook.py](E025-a-client-nobody-here-wrote/relook.py), [relook-20261218-093917.json](E025-a-client-nobody-here-wrote/relook-20261218-093917.json), $0.019): the second look now sees, under each check, the fields that the real service never returned, beside one real answer. On that check it now says the check is wrong, rewrites the answer in the real shape and keeps the case, and the app that the last repair made passes it. With 25 passed before, that is 26 of 26: the change would have gone live after the first look, without the two repairs ($0.57).

**The fourth run** ([report](../traces/mock/20261218-102900-fernhall/report.json)), 10:29 to 10:43 EAT, with that fix. The first order did not go live: it ran out of money at 31 of 32 checks.

| Step | What happened | Cost |
| --- | --- | --- |
| Interview and practice | 51 questions, 21 of 24 facts. Practice read the handbook's list of pages, never a page | $0.16 OpenRouter |
| Judge | 31 checks this time, not 19, so it cost $0.53 | $0.53 Anthropic |
| Build and gate | 28 of 32. The second look found all 4 right and told the builder why: three about holds (it asked again for what the member had said), one about an outage credit | $0.43 OpenRouter, $0.07 Anthropic |
| Repair | $0.25 left for it. It fixed the three holds, then the order had no money for another | $0.26 OpenRouter |

**Why the outage check stayed red** ([relook-20261218-102900.json](E025-a-client-nobody-here-wrote/relook-20261218-102900.json), $0.039). The app asked the handbook for the page `service-notices`. The check answered with the handbook's list of pages, the outage written into a title. Every field in it is real, so the scan found nothing, and the second look called the check right again. The real page is lines of text, but practice had never asked for a page, so no real page was there to hold the answer against.

**The fixes, for any client.** Practice now opens each page that a service's own list names, also when the service gives both, the list when asked for nothing and a page when asked for one. The second look now holds each answer against real answers to a call made the same way as the app's. With a real page beside it, run 4's check is shown as wrong (tried without a model). With real pages in practice, the judge should write the check in the real shape from the start.

**What this does not show.** That a whole run now passes. And the reading model still calls some ordinary requests exceptions (F32).

**What it cost:** $0.85 at OpenRouter and $0.60 at Anthropic for the fourth run, $1.57 and $0.75 for the third.
