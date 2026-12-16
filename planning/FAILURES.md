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
| The practice step tries no action (was F25, and again in E018) | Code reads every record that people named, then calls every service with what the answers so far hold, and asks for the refusals, also when the model's money has ended. The model comes after that, and is told once when it stops too early | `test_practice.py`: 17 of 17 services on the mock without a model. Not yet on a real run |
| A service refuses `#sales` without naming it | It is tried again without its mark whatever the refusal says. Before, this never worked on the real service | `test_practice.py` |
| A restart counts an unfinished stage at its full share (was F28) | Each stage notes what it has spent while it runs, with the call it is in at its highest price | `test_records.py` |
| The correction of the rules is cut off for lack of money | $0.055 is kept for it, where it needed about $0.04 and had $0.02 | The costs in E015. Not yet with real models |

## Open

| # | What goes wrong | What it would cost us | Fixed in plan step |
| --- | --- | --- | --- |
| F29 | **The sandbox's model service offers none of the models we use.** The harness asks it for its list and takes what is there, but a model that is missing has no stand-in of ours | Nothing is built in the sandbox | When the assignment page names the models |
| F30 | **The finished app runs as our own user.** Its builder never saw the hidden checks or our keys, but its code could read files that we can read. On the Mac and in the sandbox's image alike. None of the released apps imports anything that opens files, the network or other programs | The checks of the next version would prove nothing | Not planned before Saturday |
| F20 | **A fix round finds no money.** A first app costs about $0.78, so one fix round fits, and no more | The order fails, because nothing goes live with a failed check (the user's decision) | Open |
| F22 | **The examiner fails during a change.** The change then fails, because nothing may go live unchecked | Every ticket after the change waits until the shift ends | 4 |
| F26 | **"Keeping the rest of the kit" is read as missing parts,** and the customer gets 15% too little (TK-109, E015). The builder is now told to name what looks like a fact and is not, and the examiner writes a check for it. Not yet shown with real models | Wrong refunds | Next build |
| F27 | **The cap hides a fee that was never taken off** when part of the price was given back before (TK-119, E015). Builder and examiner have the rule now, and the mock no longer accepts the wrong amount. Not yet shown with real models | $8 too much for each such refund | Next build |
| F23 | **The gate passes an app that is wrong where no rule speaks.** 10 of 10 checks, and 5 of 33 tickets wrong, two of them with money (E014). The instructions are corrected, and not yet shown with real models | Wrong payments | 4, next first build |
| F21 | **GLM answers only 20 calls a minute for a new account.** The gate's readings use that up, and Neon takes over at a higher price | Slower and dearer live answers in a busy shift | 5: watch it in the first real run |
| F6 | **The scenario's deadline is shorter than 45 seconds** | Slow deliveries counted as missed | 3.6 / 4 |
| F7 | **A delivery is still failing after 15 minutes** | It stays stored with its last error, and nobody is told | 4 |
| F8 | **The builder reads the checks or the practice answers.** Its box holds only the product, the checks lie outside, and the models differ. All three are tested, and nobody has tried to break out of the box | The gate proves nothing | 9 |
| F9 | **Builder and examiner misread the same rule the same way.** The examiner reads the conversation itself, and still both missed two amounts in E015. In E017 the checks of version 2 missed 4 of 10 bugs planted in the app's rules | A wrong app passes the gate | Next build |
| F10 | **A customer's message gives the app orders.** The reader frames the text, the judge writes a safety check, and it passed in both runs (E013). The mock's shift with a hidden instruction has not been played with a built app | Money moved against the rules | 4 |
| F11 | **The change takes longer to build than the shift lasts.** Tried once with real models, and it did not go live (E014). New work waits, so nothing wrong is paid, but nothing is solved either | The points for the change, and every ticket after it | 4, next rehearsal |
| F12 | **Nobody can stop a run halfway.** Agent stages, discovery, and examiner stop with `var/STOP` (15 Dec). Open: stopping one order, and what happens to live traffic | No kill switch, which the brief asks for | 4 |
| F13 | **The address changes or the Mac sleeps during a run** | All deliveries missed. One of three runs lost | 5 |
| F14 | **Our mock is wrong about Sim Hours** where the Halden run showed nothing: another client may use other services or scheduled jobs. Nothing tells us how the sandbox's webhooks, limits and git remote really look: we built them from one page of the brief | We pass at home and fail there | Friday: one contract check and the practice copy first |
| F15 | **Neon is down.** It is the only model allowed to write, so it has no backup. `BuildPipeline` retries within remaining build budget | The build fails after retries | 3.6 |
| F16 | **A first app costs more than its share.** Three first builds cost $0.275, $0.310 and $0.327, and whole orders $0.69 and $0.91 (E011, E013) | The build stops unfinished | 4: a change order must cost less than a first app |

## How we think agents will fail

Predictions, written before the first build, so that we can say later which were right.

1. The builder gets a boundary wrong: day 30 or 31, exactly $250 or one cent more.
2. The builder fits the solved examples instead of the rule, so a new case breaks it.
3. Discovery stops too early. People answer only what they are asked, and the missed rule looks like a wrong decision later. **Half right
   (E010):** it never stopped early by choice. It used its questions to go deeper into a few subjects and missed whole others.
4. The judge writes checks for the rules that are easy to check, and leaves one without any.
