# Design

How the harness works, on two pages. The reasons behind each choice, and what we turned down, are in
[planning/DESIGN.md](planning/DESIGN.md). The parts and their files are in [planning/ARCHITECTURE.md](planning/ARCHITECTURE.md).

**The idea: a model reads, code decides.** A model turns a customer's message into typed facts. Plain code in the app then decides
amounts, dates and actions, so a check can prove it before release. The harness follows the same rule: models ask, write and judge, and code
decides what is released.

## The front door

One MCP server with four tools: `describe`, `submit_order`, `order_status` and `deliver` ([door.py](harness/door.py)). Work comes in over Sim
Hours' relay, or over https, where every call must be signed and less than five minutes old ([signature.py](harness/signature.py)). An order or a
delivery is **stored first and answered second**, so a restart finishes whatever was accepted. The same order sent twice is one order.

## Discovery and the mold

The harness asks the client's people in rounds, at most 60 questions. Code keeps the list of 15 subjects to cover, because a model forgets some
([discovery.py](harness/discovery.py)). The answers become the **mold**: numbered rules, each pointing at the sentences that back it
([mold.py](harness/mold.py)). The model names a sentence by its number and code fills in the words, so nothing can be misquoted. A rule that
nobody stated is a **default**, marked as such and with its reason. Then every service is tried on the client's practice copy, because a tool's
description says what goes in and never what comes out ([practice.py](harness/practice.py)). The builder and the examiner both get the words that the
services really use: in our rehearsal both had guessed `cancelled` where the record says `cancelled_by_operator`, so the gate could not see it.

*Stops holding:* when a subject is not on our list and nobody mentions it.

## The stages, and who does each

Each order has a configurable budget (`ORDER_BUDGET_USD`, default `$1.50`, raised to `$3.00` for Friday's run so live repairs and micro-mutation strengthening have headroom, with `$0.30` ring-fenced on attempt 1 so repairs are not starved). A stage sets its share aside before it starts, and is refused when the order cannot pay for it.

| Stage | Who | At most | Why |
| --- | --- | --- | --- |
| Ask the people | Gemini 4 Neon (flex first, GLM 5.3 fallback) via `LIVE_ASKERS` | $0.75 with the mold | Strong questioning avoids repeated canned replies and surfaces all hidden rules ($0.215 spent on Friday, 7/7 discovered) |
| Write the mold | Gemini 4 Neon, called directly | in the same $0.75 | The builder sees only the mold, so a mistake here costs the most |
| Try the services | GLM 5.3 / Gemini 4 Neon, called directly | $0.08 | Code runs broad search probes and `#mark` refusal pairs first ($0.00); the model fills in remaining calls |
| Write the hidden checks | Claude Opus 5.5 (Anthropic direct, automatic OpenRouter fallback) | $0.60 (`$0.50` second look, `$0.75` live shape) | Another maker's model than the builders', so it does not repeat their misreading |
| Build, and repair | Pi 1.8.0 with **our router** | $0.50 a try | GLM reads the code, Neon writes it. In Friday's build, GLM handled 4 read turns for $0.024 before escalating to Neon (`UP-EXPLORED-ENOUGH`) |
| Run the checks, release | Code, no model | $0.06 (live-reader cost) | Pass or fail is deterministic; money-moving checks run twice |
| Read a live message | GLM 5.3, Neon as its backup | not part of the order | One small call per message ($0.043 total across 391 Friday deliveries) |

The free GLM is tried first, then the paid one, then Neon. A model that fails is rested and the next one goes on. Every change of model is recorded
with its reason and with what the calls before and after it cost ([RESULTS.md](RESULTS.md), [planning/ROUTER.md](planning/ROUTER.md)).

## The checks, and how builders are kept from them

The examiner reads the people's own words, not only the mold, and writes the checks outside the product's folder
([judge.py](harness/judge.py)). It is asked again, twice at most, for each rule without a check, and what is still open is counted in its record. The gate starts the app against a small copy of the client's
services and runs every check. Checks that move money run twice, and an app with one failed check never goes live ([gate.py](harness/gate.py)).

- **The builder cannot reach them.** It runs in a container that holds only the product's folder, on a network whose only way out is our model
  gateway ([stages.py](harness/stages.py)). In the client's sandbox there is no Docker, so it is another system user, who cannot open our folders.
- **It never holds a key.** The gateway does, and it stops the stage at its share.
- **It hears what went wrong, never the check.** After a failed gate it gets the sanitized symptom and its fault layer (`reader`, `adapter`, `safety`, `idempotency`, or `rule`) and tries again while the order has money. On repair attempts, previously failing checks run fail-fast first, and progress tracks failing check sets rather than raw counts.
- **The checks are tested too.** Before release (when budget allows), a fast black-box micro-mutation probe (`planted.py`) tests money-moving checks against up to 3 AST rule mutations and asks the examiner to add up to 2 boundary checks if any survive—never showing app source code. After a run, full 10-bug mutation reports (`planted.py`, `RESULTS.md`) record everything caught or missed.
- **Live self-repair across versions.** Read services with no practice answer are tagged in `ungrounded.json`. While live, the harness watches real service answers (including 1-sample drift on ungrounded tools, type/unit mismatches, unseen words), live `world.refused` errors, crashes, and hand-over spikes—re-shaping checks and hot-swapping up to 2 gated live repairs per version, persisted across harness restarts.

*Stops holding:* the finished app itself runs as our own user, so code that a builder wrote could in principle read our files from there.

## Deployment and the traffic channel

Every product starts from a base that we wrote: retries, repeat protection and a record of each step ([base/](harness/base/)). The agent writes the
rules and the handling on top of it. Each version is its own process with its own copy of the code, checked for health before it gets traffic, and
started again if it stops ([deploy.py](harness/deploy.py)). All versions of a product share one database.

The channel answers within 20 seconds (`answer_within_s = 20.0`, capped at 4 concurrent in-flight deliveries via `asyncio.Semaphore(4)` so retries do not amplify 429 storms): `handled` when the work is done, or `deferred` while asynchronous work goes on for up to 15 minutes
([channel.py](harness/channel.py)). The first answer is stored and given again to the same `request_id`. A payment's key comes from the ticket, the
line and the action, never from the request, so the same case under a new id pays nothing twice.

Product repositories, bot commit identity (`Byline` with `Run`, `Order`, `Stage`, and `Issue` trailers), and GitHub issue tracking are implemented in [home.py](harness/home.py) (`GitHubHome` for GitHub App repos/issues, `RemoteHome` for sandbox `SIMHOURS_GIT_REMOTE`, and local `Home` fallback) and [publish.py](harness/publish.py). When `GITHUB_APP_ID` is not set in the environment—as in Friday's run—releases stay in local product repos (`RELEASES.md` records `not on GitHub`, disclosed in [CLAIMS.md](CLAIMS.md)).

*Stops holding:* it is one machine. When that is gone, so is the service.

## How a change goes live

The same stages run, but nothing starts from zero ([change.py](harness/change.py)). Only the rules that differ are written again, the examiner
corrects only their checks, and every check still runs. The old version serves all the while. The new one starts beside it, and one database
transaction makes it live. From then on:

| A delivery that | Goes to |
| --- | --- |
| Belongs to something a version already began, such as a decision it asked for | That version, which knows what it promised |
| Is new, and from before the change by the client's clock | The old version |
| Is new, and from after the change | The new version. It waits until that is live, because the old rules no longer count |

*Stops holding:* if the change cannot be built, new cases wait until they run out of time. We chose that over paying by rules the client took back.

## In the client's own sandbox

[sandbox/](sandbox/) makes one image for linux/amd64. It serves the front door on `$PORT`, calls models only through the addresses it is given,
keeps within `SIMHOURS_BUDGET_USD` and pushes every release to `SIMHOURS_GIT_REMOTE`. It discovers available models and prices from `/models`
(or optional `HARNESS_*_MODEL` overrides), automatically assigns cheap readers, a strong writer, and a disjoint judge (Anthropic or OpenAI-compatible),
generates per-stage router configs dynamically, and runs short repair stages through `router/auto` with a single-model writer pool so token ceiling clamping and traces remain active without paid-reader cache thrashing. `base/reader.py` (`ModelFactReader`) matches this portability by omitting OpenRouter-only keys on non-OpenRouter gateways, degrading on HTTP 400 to plain JSON, and stripping markdown JSON fences.

**Learning from every failure across all stages:**
- **Discovery (`harness/discovery.py`)**: duplicate canned replies and `"don't know"` brush-offs never mark a subject covered; loaded written policy pages (`PAGE`) are explicitly tracked until confirmed with a person; under-asked personas are surfaced so every role is probed.
- **Practice (`harness/practice.py`)**: deterministic `$0.00` broad search probes (`""`, `"a"`, `"e"`, `"1"`) and plural `*_ids[]` extraction discover live record IDs without guessing; `#`-marked names that succeed stripped are also probed with `#` so `samples.json` records the refusal/acceptance pair for builders and judges.
- **Live runtime & repair (`harness/base/runtime.py`, `harness/base/world.py`, `harness/channel.py`, `harness/judge.py`, `harness/live_answers.py`, `harness/pipeline.py`, `harness/products.py`)**: transient `HTTP 500` and `"internal server error"` responses retry cleanly with a `15s` per-call `McpWorld` read timeout (fitting 3–4 retries inside the 60s window); a `401`/`403` `TokenExpiredError` circuit breaker stops all outbound world calls immediately (HTTP `410` to `Channel`, cancelling all pending retries for that product), and `Channel.resume()` skips superseded past runs; `Examiner.in_real_shape()` batches 4 checks per call so large live-shape rewrites never truncate; `BUILD_GUIDE.md` covers `Reply("handled", ...)` on hand-overs, mixed integer/decimal money units, top-level vs nested text, and `PermanentWorldError` handling on all writes; `_learn_while_live()` detects wrong `deferred` hand-overs, terse/English fallback spikes, exact `(tool, args) -> error` refusals, and crashes.
