# Architecture: the parts and how they connect

Updated 15 December 2026. Solid boxes exist and are tested. Dashed boxes are planned. No order has gone
through all of them to a passed shift yet (E013). Why it is this way is in
[DESIGN.md](DESIGN.md).

```mermaid
flowchart LR
  SH["Sim Hours<br/>(or our mock)"]
  subgraph box["One container"]
    REL["Relay client<br/>relay.py"] --> DOOR["Front door<br/>door.py"]
    GATE["Signature check, for https<br/>signature.py"] --> DOOR
    DOOR --> RUN["Order runner<br/>orders.py"]
    DOOR --> CH["Traffic channel<br/>channel.py"]
    RUN --> PIPE["Stages"]
    PIPE --> D["Discover<br/>GLM asks, Neon writes the mold"] --> P["Practice<br/>try the services"] --> B["Build<br/>our router:<br/>GLM reads, Neon writes"] --> G["Gate<br/>code runs the checks"]
    P --> J["Judge<br/>Opus writes hidden checks"] --> G
    G -- "what failed, never the check" --> B
    RUN --> DB[("Store and ledger<br/>store.py")]
    CH --> DB
    DB --> TR["Trace<br/>trace.py"]
    CH --> V1["Product, version 1"]
    CH -. after the switch .-> V2["Product, version 2"]
    V1 --- PDB[("Product database")]
    V2 --- PDB
  end
  REL -- "asks for work, sends answers" --> SH
  SH -. "only with a public address" .-> GATE
  PIPE -- "factory token:<br/>people, practice services" --> SH
  V1 -- "app token:<br/>live services" --> SH
  B --> GIT["Product repository"]
  J --> CHK["Checks repository"]
  classDef planned stroke-dasharray: 5 5
  class V2 planned
```

## The files

| File | Its one job |
| --- | --- |
| `relay.py` | Fetch work from Sim Hours' relay, hand it to the front door, send the answer back. Connect again when the relay drops |
| `signature.py` | For the https way in: refuse any call that is not signed by Sim Hours or is older than 5 minutes |
| `door.py` | The four contract tools: `describe`, `submit_order`, `order_status`, `deliver` |
| `orders.py` | Run each order in the background, one at a time per product. Restart it after a crash. The only way to spend model money |
| `channel.py` | Pass a delivery to the live version, try again on failure, answer by 45 seconds |
| `store.py` | What must survive a restart: orders, stages with their cost, releases, deliveries |
| `trace.py` | Write down every event in order, with secrets hidden |
| `world.py` | Talk to the client's world with one of the two tokens |
| `contact.py` | Two practice modes: look at the world, or walk the contract with a stand-in product |
| `discovery.py` | Ask the client's people, in rounds, until enough is known. Then have the mold written, check it and correct it once |
| `mold.py` | What a mold is: numbered sentences, statements with their sources, defaults, and the checks code makes |
| `practice.py` | Try every service on the client's practice copy before anything is built, and keep what it answered or how it refused |
| `models.py` | Call a model directly, within a fixed amount of money, with a typed reply. For discovery, practice and the judge |
| `stages.py` | Run one agent stage in a box: Pi in a container that can reach only the model gateway. Judge it by its evidence, never by Pi's exit code |
| `box/` | What runs in the box: `gateway.mjs`, which holds the key and the money, and `build.sh`, which starts Pi |
| `base/` | Standalone product base copied into every product repo: HTTP server (`GET /health`, `POST /deliver`), retries, domain-keyed exactly-once actions, shared SQLite DB across versions, step record, and untrusted-text fact reader |
| `products.py` | Scaffold a product git repo from `base/`, `mold.json`, `MOLD.md`, `services.json`, and `BUILD_GUIDE.md`; verify `base/` integrity and positive passing `unittest` runs |
| `deploy.py` | Launch each product version as a standalone `python -m base` process sharing one SQLite DB, verify `GET /health`, and retire old versions |
| `judge.py` | Independent Claude Opus 5.5 examiner reading the raw conversation + mold + `services.json` to write hidden holdout checks outside `products_dir` with full rule coverage |
| `gate.py` | Deterministic holdout runner (`GateWorld` MCP server + `ReleaseGate`): runs money-moving checks multiple times, enforces safety/idempotency assertions, returns symptoms only |
| `pipeline.py` | Join discovery, repo scaffolding, Opus examiner, budgeted build stages with symptoms-only gate fix loop, health-checked deployment, live switch, and `mark_build_complete` |
| `memory.py` | Hand each build a copy of what is known about the models, and take back only well-formed facts |
| `router/` | The model router that Pi loads in the build stage, with its rules, prices and settings. See [ROUTER.md](ROUTER.md) |

## One delivery, from Sim Hours and back

1. The relay client fetches a `deliver` call with its `request_id`. Over https, the signature is checked.
2. The delivery is **stored** before anything else happens.
3. If this `request_id` already has an answer, that answer goes back and nothing else happens.
4. The channel reads which version is live and sends it the delivery. On a failure it waits, reads the live version **again** and
   retries, for up to 15 minutes.
5. The product acts on the client's services, using the app token and a key that stops a repeat from acting twice.
6. Finished in time: the answer is `handled`, with the version that served it. Still working at 45 seconds: the answer is
   `deferred`, and the work goes on.
7. The first answer is written once and never changes.

**What every product must offer:** `POST /deliver` takes `{request_id, kind, virtual_now, payload}` and returns `{status, summary}`, where
`status` is `handled`, `deferred` or `rejected`. The channel may send the same request again, so a repeat must be safe.

## One order, from request to live

1. `submit_order` stores the order and answers at once. The work runs behind it.
2. Stages run in order, each with money set aside from the order's $1. Discovery, practice, judge, build, gate.
3. The gate releases a version only when the hidden checks pass. If not, the builder hears what went wrong, never the check, and tries again
   while the order has money.
4. The version starts and is checked for health. *Beside an old one: planned, with the change order.*
5. One database transaction makes it live. The next delivery attempt reads the new version. Built.
6. The harness reports to Sim Hours: `mark_build_complete` for a first build, `report_change_live` for a change.

## Who may see what

| | Factory token | App token | Hidden checks | Other orders |
| --- | --- | --- | --- | --- |
| Harness | yes | yes | yes | yes |
| Builder agent | no | no | **no** | no |
| Judge (Opus) | no | no | yes, it writes them | no |
| Product, once live | no | yes | no | no |

The builder's box holds only the product's own folder, so it cannot reach the checks, the tokens, `twin/` or `traces/`. A live product
gets a short list of settings from us, and none of our keys except the one for reading messages.

## Where the records go

| Record | Where | In git |
| --- | --- | --- |
| How things are now | `var/harness.db` | No |
| How they got there, one line per event | `traces/live/<product>.jsonl` for real runs, `traces/mock/<run>/` for our mock | Yes |
| The score of a mock run | `traces/mock/<run>/report.json` | Yes |
| In Sim Hours' sandbox | The folder it gives in `SIMHOURS_WORKDIR` | Only what we push |

For Saturday, `ledger/`, `deliveries/` and `RELEASES.md` will be written by a script from the store.
