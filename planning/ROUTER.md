# The router, updated for this week

Planned and built on 15 December 2026. The Week 1 router stays as it was graded, in `delivery-challenge-ii`. This repo has its own
copy in [router/](../router/), and this page lists everything that differs.

**In one line:** a routed build of one small page cost $0.137 on average, against $0.213 for Neon alone, and all of them passed the
same 11 hidden checks (E008). Two runs each, so treat it as a first sign, not a proven number.

## What the real models told us (E006)

| We thought | We measured | So |
| --- | --- | --- |
| Free GLM 5.3 saves money | It refused **all 31 calls** in half an hour: one shared provider, overloaded | It has a backup, and the router remembers who is down |
| Neon does not reuse prompts unless asked | It does, with or without our setting: 63% of a 5,500-token prompt | Monday's "four times more expensive" was wrong |
| Neon may refuse a conversation GLM started | It carries on, and so does GLM after Neon | The router can switch in the middle of a session |
| Raising effort keeps the cache, as on Claude | On Neon it **loses** it, 3 times out of 3 | Effort goes up once and stays |

## What changed

| # | Week 1's router | Now | Where |
| --- | --- | --- | --- |
| R1 | A failed cheap call went straight to a dearer model | **A backup on the same level first:** free GLM, then paid GLM, then Neon (for a few hours on 18 December the paid one came first) | `nextAfter` in `index.ts` |
| R2 | Forgot a failure at once | **Remembers who is down,** from one task to the next. Rest is 1 minute, then 2, then 4, up to 15. A slow model rests too | `memory.ts` |
| R3 | A model the service does not have ended the session, and Pi reported success (E004) | **The next model takes over** in the same session. The missing one rests for an hour | `message_end` in `index.ts` |
| R4 | A test command that ran no tests counted as a pass, 9 times out of 13 | **A pass counts only when a passing test can be seen** in the output | `TEST_PASS` in `state.ts` |
| R5 | At the spending limit it went on with a cheaper model | **It stops.** Until then each reply may only be as long as the money left allows | `keepUnderCeiling` in `index.ts` |
| R6 | Effort went up and down | **Up once, then it stays** | `policy.yaml`, `policy.ts` |
| R7 | Pi shortened a conversation only near the model's limit, and paid a model to summarise it | **At 100,000 tokens, and the router writes the summary itself for nothing:** every request, the files read and changed, the last commands, where the tests stand, what was said | `session_before_compact` in `index.ts` |
| R8 | Nothing stopped the judge from being added as a builder | **The router refuses to start** if the judge is in the list, under any of its names | `loadPolicy` in `policy.ts` |
| R9 | The model that read the code could also make the first change | **Its change is refused,** and Neon decides for itself in the same conversation | `tool_call` in `index.ts` |

All but R4 are switched on in `policy.yaml`, so the copy still behaves as graded when it is given Week 1's policy. Week 1's own tests
run against it to prove that.

**A build starts at low effort.** Thinking is what Neon charges most for. At medium, it was 41% of one build's cost and 66% of
another's, and neither finished under $0.25. At low, all four builds finished.

## How one task helps the next

Three things can be carried over, from safest to riskiest.

| | What | State |
| --- | --- | --- |
| 1 | **Facts about the models:** who is down, who is slow, how much each really caches | **Built.** The router learns them. `harness/memory.py` hands a copy to each build and takes back only well-formed facts |
| 2 | **The common base** every product starts from. When a check catches a mistake any client could have, the fix goes there, with a test | With the first build |
| 3 | **Lessons for the builder,** such as "test the day before and after every limit". Only if the lesson names no client and a check has shown that it helps | After the second client |

**What may never be learned:** a client's rules, the spending limit, the judge, or who may write code. Memory changes who is asked
first. It cannot loosen a rule, and a test proves it.

**How we see it working:** `scripts/router_report.py` prints one line per build: cost, refused calls, switches and cache. In E007 the first
task met a busy model and lost a call. The second task, with the same memory, lost none.

## How we know

| Check | Result |
| --- | --- |
| Router tests | 79 pass, 59 of them from Week 1 |
| Bugs planted in the router, one at a time | 31 of 31 caught |
| Real Pi with scripted models: free model busy, missing, both GLMs down, Neon down, money gone, long conversation ([E007](../experiments/README.md)) | All 8 end as they should |
| Real models, one small page ([E008](../experiments/README.md)) | 6 of 6 products pass all 11 hidden checks |

## What is still weak

- **Neon has no backup.** If it is down, the build fails after four retries. Moving its work to GLM would break the rule that the
  stronger model writes.
- **The saving rests on two runs each,** on one easy page. Nobody has measured a whole first app.
- **The shortened conversation has not met a real model yet.** No real build came near 100,000 tokens.
- **We have not read what the free provider does with the text it receives.** Our clients are invented. With a real client, that
  comes first.
- **Most of the rule numbers are still Week 1's,** chosen for other models.
