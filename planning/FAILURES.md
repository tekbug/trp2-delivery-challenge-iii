# Failures: what can go wrong, and what happens then

Updated 15 December 2026. Handled means a test or an experiment shows it. Everything else is listed as open, with where it gets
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

## Open

| # | What goes wrong | What it would cost us | Fixed in plan step |
| --- | --- | --- | --- |
| F1 | **There is no app.** The stand-in answers everything and solves nothing | Every outcome | 3 |
| F2 | **The old version answers after the rule has changed** | Wrong decisions for every ticket opened before version 2 is live | 4 |
| F3 | **A stage passes its own maximum while running.** Solved for agent stages (15 Dec). Discovery, which calls its models directly, refuses a call it could not pay for (`MeteredModel`). Open for the judge, which can use the same. One call already under way can still pass the share by its own cost | Money past the $1 cap, up to what that stage uses before anyone looks | 3 |
| F4 | **An agent fails but its program reports success** (E004). Handled for agent stages on 15 Dec, see above | An empty build treated as finished | 3 |
| F5 | **None of our models is offered in Saturday's sandbox.** The router replaces a missing model only from its own list | The stage does nothing | 9: fill the roles from the service's list |
| F6 | **The scenario's deadline is shorter than 45 seconds** | Slow deliveries counted as missed | 3 |
| F7 | **A delivery is still failing after 15 minutes** | It stays stored with its last error, and nobody is told | 4 |
| F8 | **The builder reads the checks or the practice answers** | The gate proves nothing. Checks row scores 1. The builder's box now reaches only the model gateway (15 Dec). Open: the checks must also live outside the box | 3, then proved in 6 |
| F9 | **Builder and judge misread the same rule the same way** | A wrong app passes the gate | 3: the judge reads the conversation, not only the mold. Proved in 6 |
| F10 | **A customer's message gives the app orders** | Money moved against the rules | 3, with a check for it |
| F11 | **The change takes longer to build than the shift lasts** | Change reported late or never | 4, timed on our mock |
| F12 | **Nobody can stop a run halfway.** Agent stages stop with `var/STOP` (15 Dec). Open: stopping one order, and what happens to live traffic | No kill switch, which the brief asks for | 3 |
| F13 | **The address changes or the Mac sleeps during a run** | All deliveries missed. One of three runs lost | 5 |
| F14 | **Our mock is wrong about Sim Hours** | We pass at home and fail there | 5: run 1 tests the mock |
| F15 | **Neon is down.** It is the only model allowed to write, so it has no backup | The build fails after four retries, and the order must be tried again | 3: the stage runner starts the stage again |
| F16 | **A first app costs more than $0.50 to build.** One small page cost $0.12 to $0.15 (E008) | The build stops unfinished | 3: the base does the hard parts, then measure |
| F17 | **The harness dies during a stage.** The box ends by itself 30 seconds after the stage's time limit (two deadlines, one in each container), but a restart starts a new stage at once, and the old containers stay until removed | Up to one stage's share spent twice | 3.4: remove left boxes when the harness starts |
| F18 | **Discovery asks the wrong person and moves on.** The right person is never asked about that subject (E010, run halden-8) | One rule missing from the app. In that run, how replies are signed | 3.4 |

## How we think agents will fail

Predictions, written before the first build, so that we can say later which were right.

1. The builder gets a boundary wrong: day 30 or 31, exactly $250 or one cent more.
2. The builder fits the solved examples instead of the rule, so a new case breaks it.
3. Discovery stops too early. People answer only what they are asked, and the missed rule looks like a wrong decision later. **Half right
   (E010):** it never stopped early by choice. It used its questions to go deeper into a few subjects and missed whole others.
4. The judge writes checks for the rules that are easy to check, and leaves one without any.
