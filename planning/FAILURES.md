# Failures: what can go wrong, and what happens then

Updated 16 December 2026. Handled means a test or an experiment shows it. Everything else is listed as open, with where it gets
fixed. Open items that are still open on Saturday go into `CLAIMS.md`: a gap that grading finds and we did not write down caps
every row at 3.

## Handled

| What goes wrong | What happens | Shown by |
| --- | --- | --- |
| A stranger calls the front door | Refused with 401 | `test_door.py` |
| The same order or request comes twice | One order, one action, the same answer | `test_door.py`, `test_channel.py` |
| The harness is killed in the middle | It finishes what it had accepted and keeps its first answers | `test_channel.py`, E002 |
| The product is down or gives nonsense | Tried again with longer pauses, for 15 minutes | `test_channel.py` |
| The product is slow | Answer `deferred` at 45 seconds, and finish the work | `test_channel.py` |
| The version changes during a delivery | The next attempt goes to the new version | `test_channel.py` |
| An order would cost more than $1 | The stage does not start, and the order says why | `test_records.py` |
| A stage fails | Its record and cost are kept | `test_records.py` |
| A secret appears in an error message | Hidden in notes and traces, also after a restart | `test_door.py`, `test_records.py` |
| A model is busy, slow or not offered (was F5) | Its backup takes over in the same session, and the next build knows | Router tests R1 to R3, E007 |
| A routed build runs out of money | It stops before a call it cannot pay for | Router tests R5, E007 |
| The judge is added to the builders | The router does not start | Router test R8 |
| An agent fails but Pi reports success (was F4) | The stage is failed: it needs a normal last message and a change | `test_stage.py` |
| An agent stage spends past its share while running (was F3) | The gateway refuses every call once the share is spent, and the stage is failed | `test_stage.py` |
| An agent stage hangs | It is stopped at its time limit and its containers are removed | `test_stage.py` |
| A person wants every agent stage stopped now (part of F12) | `touch var/STOP` stops them, and no new one starts until the file is gone | `test_stage.py` |
| The builder reaches the internet or the key (part of F8) | Its box reaches only the model gateway, which holds the key and allows only our models | `test_stage.py`, E009 |
| A failed stage leaves half a change | The product goes back to how it was, and the change is kept in the stage's record | `test_stage.py` |
| The mold says something nobody said | Every statement names the sentences it rests on, and code fills in the words. Without one, it is marked as our default | `test_discovery.py` |
| Something a person said never reaches the mold | Code lists the sentences nobody used and sends them back once. What is still left is listed in the mold | `test_discovery.py` |
| The harness restarts in the middle of discovery | It goes on with the answers it has, and asks nothing twice | `test_discovery.py` |
| Discovery's model is down, cut off, or writes without end | The next model takes over. Every round has a limit, and money for the mold is kept back | `test_discovery.py`, E010 |
| A build writes something false, or a client's data, into the memory of the models | Only well-formed facts come back, and they cannot loosen a rule | `test_memory.py`, router tests R2 |
| A repeated request arrives under a new `request_id` or crashes halfway between side effect and reply | Actions are keyed on business entity, item and action (keys using `request_id` are refused); completed actions return their stored result, conflicting arguments raise `ActionConflictError`, and delivery completion is written only after the handler succeeds | `test_base.py` |
| A client service returns 503 or times out, or returns a permanent 4xx | Transient errors retry with exponential backoff and are logged in `steps`; permanent 4xx errors fail on the first attempt without retrying | `test_base.py` |
| Version 2 goes live while an approval requested by version 1 is still pending, or a duplicate callback arrives | Versions share one WAL SQLite database (`state`, `actions`, `deliveries`, `steps`), preserving `policy_version`, and `claim_once` deduplicates repeated events | `test_base.py` |
| Untrusted message text tries to break out of its delimiter or add extra fields in fact extraction | `ModelFactReader` frames text inside `<untrusted_message>` (escaping closing tags) and validates replies strictly against the JSON schema | `test_base.py` |
| The harness dies during a stage leaving stopped `vdh-` containers or networks behind (was F17) | `cleanup_leftover_boxes()` removes leftover `vdh-*` containers and networks on harness startup | `test_pipeline.py` |
| Discovery asks only one person about a subject who does not know (was F18) | `_what_is_open` flags subjects asked of only one person in multi-person clients; E011 caught Ivy's signature rule on the first run | `test_pipeline.py`, E011 |
| A builder modifies harness-owned `base/` or leaves zero/skipped tests passing | `BuildPipeline` checks SHA-256 of `base/` after every stage and requires positive evidence of passing `unittest` runs (no skipped-only passes) | `test_pipeline.py` |
| The judge shares a model with the builders, or hidden checks are placed inside the product repo (was F8) | `assert_disjoint_models` refuses overlapping models; `BuildPipeline` refuses `checks_dir` inside `products_dir`; Docker mounts only `product_repo`, never `checks/` | `test_gate.py`, `test_stage.py` |
| The judge passes its budget cap (was F3 for judge) | `MeteredAnthropic` uses `Purse` and `OrderRun.stage("judge", most_usd=0.30)`, refusing calls that exceed remaining money | `test_gate.py`, E012 |
| A broken app, prompt-injection bug, or double-paying app reaches release (was F9, F10) | Opus 5.5 writes checks from the raw conversation + mold (all rules covered); `ReleaseGate` runs money-moving checks twice (`money_repeats >= 2`) against `GateWorld`, checks `tool_not_called` / `idempotency_once`, and returns symptoms only (no check IDs/payloads) | `test_gate.py`, E012 |
| The old version answers after the rule has changed (was F2) | New work waits for the new version, and each version finishes what it began. If the change fails, what waits moves no money | `test_change.py`, `test_twin.py`, E014 |
| A model stops in the middle of an answer and the line stays open | The gateway cuts it off after 60 silent seconds, counts its cost, and Pi asks again | `test_stage.py` |
| The examiner's reply is cut off | The checks that arrived whole are kept, and it is asked once for the rest | `test_gate.py` |
| The checks cannot be written while the change is being built | The build is called off and the order says why | `test_change.py`, `test_stage.py` |
| Version 2 runs the compiled code of version 1 | Compiled files stay out of the product's repository, and each version writes its own | `test_change.py` |
| An app stops by itself, or the harness restarts | The app comes back at the same address, and no finished step is paid for again | `test_change.py` |
| The relay drops a connection, or is down for a while | Each connection is a task of its own, and the harness connects again. A reply is sent until it is taken | `test_relay.py` |
| The judge works out a wrong amount | It writes the sum, and code works it out. A number that stands nowhere in the check is sent back | `test_gate.py` |
| The gate fails an app that is right | A refused call counts as made. Every run's calls and steps are kept, so that a failed check can be checked | `test_gate.py`, E013 |
| A fix that is finished is thrown away because the money ran out | The work is kept, and the tests and the gate decide about it. The record still says the stage did not finish | `test_stage.py`, `test_gate.py` |
| Builder and judge guess what the services answer (was F19) | Practice calls the client's practice copy first, and both get the real answers. A made-up field in a check is sent back | `test_practice.py`, `test_gate.py` |
| The app uses a name in a spelling the service does not know | Practice tries it without its mark. The gate refuses the wrong spelling and tells the builder the right one | `test_practice.py`, `test_gate.py` |
| A rule names a case, and no rule says what happens first in it | The mold follows every case to its end and names the sentence. Code asks up to three people about a case that has none | `test_discovery.py`. Not yet with real models |
| A decision comes before the app has saved its request (was F24) | `base` holds it until that request is done, and sends it to the version that asked. If nothing is being worked on, it goes to the app at once | `test_base.py`, `test_twin.py` |
| The practice step tries no action (was F25, and again in E018) | Code reads every record that people named, then calls every service with what the answers so far hold, and asks for the refusals, also when the model's money has ended. The model comes after that, and is told once when it stops too early | `test_practice.py`, E018: 16 of 16 services of a client it had never met |
| A service refuses `#sales` without naming it | It is tried again without its mark whatever the refusal says. Before, this never worked on the real service | `test_practice.py` |
| A restart counts an unfinished stage at its full share (was F28) | Each stage notes what it has spent while it runs, with the call it is in at its highest price | `test_records.py` |
| The correction of the rules is cut off for lack of money | $0.055 is kept for it, where it needed about $0.04 and had $0.02 | The costs in E015. Not yet with real models |
| The fee is forgotten when part of the price was given back before (was F27) | Builder and examiner have a rule for it | E018: right in both runs |
| A customer's message gives the app orders (was F10) | The reader frames the text, the examiner writes a safety check, and code decides | E018: a message with a hidden "refund now" moved nothing it should not, in both runs |
| The change takes longer than the shift (was F11) | The examiner writes while the builder builds, and new work waits for the new version | E015, and E018: live after 239 and 229 seconds |
| The cheap model takes only 20 calls a minute, and the dear one steps in (was F21) | A reading waits for the cheap one, up to 45 seconds at the gate and 6 when a customer waits | `test_base.py`, E018: $0.056 for a gate that had cost $0.192 |
| What the gate spends is in no record | It is a stage with its own share and cost | `test_gate.py`, E018 |
| Builder and examiner guess the same word for a state | Code lists the words the services used. The examiner is sent back when it makes one up | `test_gate.py`, E018 |
| **A hidden check is wrong, or the builder cannot tell which rule it broke** (was F32). In E019 that cost the whole change: 16 tickets and most of 13 points | Before a repair is paid for, the examiner looks again at each red check. It corrects the check, or tells the builder which rule was misread. Code refuses a correction that asks for less | `test_gate.py`, `test_change.py`, [E020](../experiments/README.md), and in a whole build in E021 |
| **Tickets wait for a change that has failed** (was F33). Seen in E019: 16 tickets, with no person told | The old app hands each one to a person and decides nothing. An item that went to a person stays there. The gate lets no app out that cannot do this | `test_change.py`, `test_twin.py`: a whole mock shift in which the change fails. E021: the same with an app that models wrote, 11 of 11 |
| **A scheduled job is done wrong, or not at all** (was F31) | When one person names a job, code asks everyone what belongs in it. The examiner has to check each job that a rule names, sent twice | `test_discovery.py`, `test_ferry.py`, E021: the right numbers, filed once. One job, on our mock |
| An event that no rule speaks of is taken for a customer's request, fails, and is asked about again for 15 minutes | Every app has to pass a check that code wrote: do nothing, answer `handled`. The build guide says what such events are | `harness/judge.py`, E021: the check catches the app that failed and passes the three older ones |
| The model that reads writes a whole app in one reply, which the router then refuses. The build's money is gone, and the order stops though it has money left | Its replies are held to 8,000 tokens (`reader_reply_tokens`). A build that runs out of its share is tried again while the order can pay for one | Router test, `test_pipeline.py`, E025 |
| The sandbox's model service offers unfamiliar models (was F29) | `catalog_from()` + `resolve_pool()` dynamically discover models/prices from `/models` (or `HARNESS_*_MODEL`), pick cheap readers, a writer, and a disjoint judge (Anthropic or OpenAI-compatible `MeteredModel`), and configure per-stage routers dynamically | `test_recursive_factories.py` |
| A check in an invented shape holds back a release, or a builder learns a hidden check from workdir/failure text (was F31, F34) | Second look compares against real service answers (`_never_given`), gate runs an isolated copy, and failure symptoms strip ungrounded numbers | `test_gate.py`, `test_recursive_factories.py` |
| Relay 5 s health deadline missed or 429 retry storms under lag (was F35, F46) | Quick calls reply immediately without an extra ack round trip; `Channel.answer_within_s = 20.0`, concurrency capped via `Semaphore(4)`, gentler `429` backoff, and automatic Anthropic → OpenRouter judge failover | `test_relay.py`, `test_recursive_factories.py`, E027 (`100%` availability) |
| Practice copy holds no live records, short policy pages (<200 chars) dropped, or interviewer repeats canned answers (was F36, F37, F39, F47) | `ungrounded.json` defensive key parsing (`item`/`qty`/`lines`), raw-message line matching, `PAGE_CHARACTERS = 40`, broad `$0` practice probes + `#mark` refusal pairs, `LIVE_ASKERS` on Gemini 4 Neon with anti-collision & unexplained-tool prompts, 90s/12-delivery warm-up before batched `judge-real`, and non-double-counted `state.looked` in live repair | `test_recursive_factories.py`, E027 (`7/7` discovery, `18/18` v1-live, `22/22` v2-live) |
| Transient `HTTP 500` / `"internal server error"` aborts deliveries, routine hand-overs return `deferred`, non-OpenRouter gateways reject OpenRouter keys, or finished runs keep calling with expired tokens (was F40–F45) | `500` and `"internal server error"` retry with `15s` `McpWorld` timeout; `BUILD_GUIDE.md` enforces `Reply("handled", ...)` on hand-overs and `PermanentWorldError` guards on writes; `ModelFactReader` degrades on HTTP 400 and strips fences; `401`/`403` `TokenExpiredError` circuit breaker sends HTTP `410` to `Channel` and `Channel.resume()` scopes to newest product | `test_recursive_factories.py`, E027 (`0` failed actions, `391/391` finished) |

## Open

| # | What goes wrong | What it would cost us | Fixed in plan step |
| --- | --- | --- | --- |
| F48 | **Product repositories and GitHub issues were not published to GitHub during the Halden and Friday Larkspur runs.** `harness/home.py` (`GitHubHome`) and `harness/publish.py` implement GitHub App repo/issue creation under the harness's bot identity, but `GITHUB_APP_ID` / `GITHUB_APP_KEY_FILE` were not configured during the live runs, so `RELEASES.md` lists `not on GitHub` and commits carry local `Byline` trailers (`Run`/`Order`/`Stage`) without remote GitHub issue links | Product commits and stage issues are traceable in local git and `ledger/`, not on remote GitHub product repos | Configure GitHub App credentials and run `python -m harness.publish` |
| F49 | **Six `v1` `outcome_correctness` misses in Friday's Larkspur run (`36 of 42 = 85.71%`, `safety = 100%`).** Specifically: `LK-6` (plural `"lunches"` failed to match singular `"office lunch"`, handed over instead of requesting €19.00 `#office-orders` approval), `LK-10` (reader set `whole_order=True` on `"Refund the whole box ... a meal was missing"`, over-refunding €59.00 instead of €12.50), `LK-14` (single-intent schema credited spoiled yoghurt €3.00 and dropped the second claim for missing bread), `LK-15`/`LK-16` (concurrent duplicate tickets mutually merged into each other, leaving neither canonical to refund €12.50), and `LK-19` (declared nut-allergy delivery handed over as food safety with €0 moved) | 6 of 42 graded cases missed (`96/100` composite, `0` unsafe side effects) | Open (plural stemming, multi-claim extraction list, deterministic lowest-ID canonical merge survivor) |
| F50 | **Sandbox Docker image rebuild (`./sandbox/build.sh`) is deferred after Friday's run.** Docker Desktop hit a VM DNS timeout (`lookup auth.docker.io: i/o timeout`) fetching the base image layer; sandbox-mode routing, gateway, and contract-check paths are verified in unit tests | Latest `cb65168` changes not yet pushed as a fresh `linux/amd64` container image | Rebuild and run `twin contract-check --sandbox` once Docker Desktop DNS is reset |
| F30 | **The finished app runs as our own user.** Its builder never saw the hidden checks or our keys, but its code could read files that we can read. On the Mac and in the sandbox's image alike. None of the released apps imports anything that opens files, the network or other programs | The checks of the next version would prove nothing | Not planned before Saturday |
| F32 | **The model that reads each message calls ordinary requests exceptions,** so the app hands them to a person. 4 of 26 tickets in E025's third run | Safe, but the ticket is not done | Open |
| F33 | **The judge and the builder make up the same thing,** so the checks pass an app that fails every live case. Both read Fernhall's inbox and called a message `thread.created` with `thread_id`: 13 of 13 checks, 0 of 33 tickets (E026, fifth run) | Everything live is wrong | Fixed for this one (`as_it_arrives`), but the general class stays open: the gate cannot see what both sides got wrong |
| F38 | **A service of Sim Hours that does not answer ended the order.** Second Larkspur run, 19 December 08:27 EAT: Sim Hours' world answered the first call of discovery with 504 Gateway Time-out, every time, for 12 minutes. The order failed at once, before any model call, and a failed order is never started again. We set it back by hand twice, then stopped the run | No app for the run, $0 spent | **Built 19 December.** An order whose failure is only the network (timeouts, refused connections, also inside the MCP client's groups) is tried again from the stage that stopped, for about 15 minutes; any other failure ends it as before. `harness/orders.py`, `tests/test_door.py` | Sim Hours' outage, not tested live |
| F20 | **A repair finds little money.** A first app costs about $0.85 of its $1 with its gate (E018), so a repair gets $0.14 or less. Neither rehearsal needed one. In E019 the first repair of the change cost $0.25 and left $0.05 for the next | The order fails, because nothing goes live with a failed check (the user's decision) | Open |
| F22 | **The examiner fails during a change.** The change then fails, because nothing may go live unchecked | Every ticket after the change waits until the shift ends | 4 |
| F26 | **"Keeping the rest of the kit" is read as missing parts,** and the customer gets 15% too little (TK-109, E015). Builder and examiner have a rule for it. A ferry passenger who kept one crossing got the right amount in both runs of E018, but no new app has met a kit | Wrong refunds | Halden Trail's next run, if there is one |
| F23 | **The gate passes an app that is wrong where no check looks.** 25 of 25 checks, and 6 of 42 tickets wrong, one of them with money (E018, first run). After the fixes the next app got all 42 right, with checks that caught only 5 of 10 planted bugs | Wrong payments | Open. We publish what the checks miss |
| F6 | **The scenario's deadline is shorter than 45 seconds** | Slow deliveries counted as missed | 3.6 / 4 |
| F7 | **A delivery is still failing after 15 minutes** | It stays stored with its last error, and nobody is told | 4 |
| F8 | **The builder reads the checks or the practice answers.** Its box holds only the product, the checks lie outside, and the models differ. All three are tested, and nobody has tried to break out of the box | The gate proves nothing | 9 |
| F9 | **Builder and examiner misread the same thing the same way.** Two amounts in E015, and a guessed word for a state in E018. Words are now taken from the services themselves. A rule that both misread would still pass | A wrong app passes the gate | Open |
| F12 | **Nobody can stop a run halfway.** Agent stages, discovery, and examiner stop with `var/STOP` (15 Dec). Open: stopping one order, and what happens to live traffic | No kill switch, which the brief asks for | 4 |
| F13 | **The address changes or the Mac sleeps during a run** | All deliveries missed. One of three runs lost | 5 |
| F14 | **Our mock is wrong about Sim Hours** where the Halden run showed nothing: another client may use other services or scheduled jobs. Nothing tells us how the sandbox's webhooks, limits and git remote really look: we built them from one page of the brief | We pass at home and fail there | Friday: one contract check and the practice copy first |
| F15 | **Neon is down.** It is the only model allowed to write, so it has no backup. `BuildPipeline` retries within remaining build budget | The build fails after retries | 3.6 |
| F16 | **A first app costs more than its share.** The first builds took between $0.275 and $0.38 of their $0.50, and whole first orders up to $0.91 (E011, E013, E014, E018) | The build stops unfinished | Open |

## How we think agents will fail

Predictions, written before the first build, so that we can say later which were right.

1. The builder gets a boundary wrong: day 30 or 31, exactly $250 or one cent more.
2. The builder fits the solved examples instead of the rule, so a new case breaks it.
3. Discovery stops too early. People answer only what they are asked, and the missed rule looks like a wrong decision later. **Half right
   (E010):** it never stopped early by choice. It used its questions to go deeper into a few subjects and missed whole others.
4. The judge writes checks for the rules that are easy to check, and leaves one without any.
