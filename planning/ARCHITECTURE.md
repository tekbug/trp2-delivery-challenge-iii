# Architecture: the parts and how they connect

Updated 16 December 2026. Solid boxes exist and are tested. Dashed boxes are planned. No order has gone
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
    CH -- "what began before the change" --> V1["Product, version 1"]
    CH -- "what came after the change" --> V2["Product, version 2"]
    V1 --- PDB[("Product database")]
    V2 --- PDB
  end
  REL -- "asks for work, sends answers" --> SH
  SH -. "only with a public address" .-> GATE
  PIPE -- "factory token:<br/>people, practice services" --> SH
  V1 -- "app token:<br/>live services" --> SH
  B --> GIT["Product repository"]
  J --> CHK["Checks repository"]
```

## The files

| File | Its one job |
| --- | --- |
| `relay.py` | Fetch work from Sim Hours' relay, hand it to the front door, send the answer back. Connect again when the relay drops |
| `signature.py` | For the https way in: refuse any call that is not signed by Sim Hours or is older than 5 minutes. A signed event may come to any address: the secret that signed it says which run it belongs to |
| `door.py` | The four contract tools: `describe`, `submit_order`, `order_status`, `deliver` |
| `orders.py` | Run each order in the background, one at a time per product. Restart it after a crash. The only way to spend model money |
| `channel.py` | Pass a delivery to the live version, try again on failure, answer by 45 seconds |
| `store.py` | What must survive a restart: orders, stages with their cost, releases, deliveries |
| `trace.py` | Write down every event in order, with secrets hidden |
| `world.py` | Talk to the client's world with one of the two tokens |
| `contact.py` | Two practice modes: look at the world, or walk the contract with a stand-in product |
| `discovery.py` | Ask the client's people, in rounds, until enough is known. Then have the mold written, check it and correct it once |
| `mold.py` | What a mold is: numbered sentences, statements with their sources, defaults, and the checks code makes |
| `change.py` | A change order: what the change leaves open, which rules and cases are different now, and the old numbers it left behind |
| `carry.py` | Only for our rehearsals: start an order from what an earlier run already paid for |
| `practice.py` | Try every service on the client's practice copy before anything is built, and keep what it answered or how it refused. Code reads every record that the client's people named. The words a service uses for a state or a type go to the builder as `words.json`, and the examiner may use no others |
| `models.py` | Call a model directly, within a fixed amount of money, with a typed reply. For discovery, practice and the judge |
| `stages.py` | Run one agent stage in a box: Pi in a container that can reach only the model gateway. Without Docker, Pi runs as another system user on a copy of the product, with the gateway beside it. Judge it by its evidence, never by Pi's exit code |
| `box/` | What runs in the box: `gateway.mjs`, which holds the key and the money, and `build.sh`, which starts Pi |
| `base/` | Standalone product base copied into every product repo: HTTP server (`GET /health`, `POST /deliver`), retries, domain-keyed exactly-once actions, shared SQLite DB across versions, step record, and untrusted-text fact reader |
| `products.py` | Scaffold a product git repo from `base/`, `mold.json`, `MOLD.md`, `services.json`, and `BUILD_GUIDE.md`; verify `base/` integrity and positive passing `unittest` runs |
| `home.py` | Where others can see a product. On GitHub a GitHub App makes the repository, one issue for each order and one for each failed gate, and each commit names its run, order, stage and issue. In the sandbox the commits go to `SIMHOURS_GIT_REMOTE`. If it is down, the release goes on and the problem is kept |
| `deploy.py` | Launch each product version as a standalone `python -m base` process sharing one SQLite DB, verify `GET /health`, and start an app that stopped by itself again at the same address |
| `judge.py` | Independent Claude Opus 5.5 examiner reading the raw conversation + mold + `services.json` to write hidden holdout checks outside `products_dir` with full rule coverage. Similar checks come as their difference from another one, and the examiner is asked again, at most twice, until every rule has a check. When a check is red it looks again: it corrects the check, or says which rule the app broke |
| `gate.py` | Deterministic holdout runner (`GateWorld` MCP server + `ReleaseGate`): runs money-moving checks multiple times, enforces safety/idempotency assertions, returns symptoms only |
| `planted.py` | After a run: puts one bug at a time into a copy of the released app's `rules.py` and writes which hidden checks catch it. The model's earlier answers are used again, so it costs about a cent |
| `publish.py` | After a run: sends each product's repository to GitHub, and the hidden checks to a repository of their own |
| `pipeline.py` | Join discovery, repo scaffolding, Opus examiner, budgeted build stages with symptoms-only gate fix loop, health-checked deployment, live switch, and `mark_build_complete` |
| `memory.py` | Hand each build a copy of what is known about the models, and take back only well-formed facts |
| `router/` | The model router that Pi loads in the build stage, with its rules, prices and settings. See [ROUTER.md](ROUTER.md) |

## The sandbox's image

`sandbox/Dockerfile` makes one image for linux/amd64, and `sandbox/build.sh` builds it. Inside it `SIMHOURS_WORKDIR` is set, and then:

| What | In the sandbox | On our machine |
| --- | --- | --- |
| Way in | The front door on `$PORT`, always | The relay, or https with a secret |
| Models | The addresses and the key we are given. Only those of our models that the service lists | OpenRouter and Anthropic |
| Builder | Another system user | Docker containers |
| Product repository | Pushed to `SIMHOURS_GIT_REMOTE`. If main there holds other commits, to a branch with the product's name | GitHub, or only this machine |

`python -m twin <scenario> --sandbox` runs the image as the client would: one model service with one key, one git remote, no relay.

## One delivery, from Sim Hours and back

1. The relay client fetches a `deliver` call with its `request_id`. Over https, the signature is checked.
2. The delivery is **stored** before anything else happens.
3. If this `request_id` already has an answer, that answer goes back and nothing else happens.
4. The channel finds the version whose rules count for it, and sends it the delivery. On a failure it waits, looks **again** and
   retries, for up to 15 minutes. See [below](#which-version-takes-a-delivery).
5. The product acts on the client's services, using the app token and a key that stops a repeat from acting twice.
6. Finished in time: the answer is `handled`, with the version that served it. Still working at 45 seconds: the answer is
   `deferred`, and the work goes on.
7. The first answer is written once and never changes.

### Which version takes a delivery

| The delivery | Goes to | Why |
| --- | --- | --- |
| Is about something a version already began, such as an approval it asked for, or the same ticket again | That version | It knows what it promised, and under which rules |
| Is new, from before the change by the client's clock | The old version | Those were the rules then, however late it arrives |
| Is new, from after the change | The new version. Until that is live, the delivery waits and the answer is `deferred` | The old rules are no longer the client's |
| Is new, from after a change that **failed** | The old version, at `POST /hand-over`. It gives the item to a person and decides nothing. Whatever comes about that item later goes the same way | Its rules will not come, and nobody may decide by the old ones |

The live product answers "who began this?" from the database that all versions share (`POST /begun-by`). It goes by the item's own id: two tickets
about one order are two items. Nothing is paid by rules that the client took back.

An event that no rule speaks of, such as the news that a refund has arrived, is answered `handled` and changes nothing.

**What every product must offer:** `POST /deliver` takes `{request_id, kind, virtual_now, payload}` and returns `{status, summary}`, where
`status` is `handled`, `deferred` or `rejected`. `POST /hand-over` takes the same and gives the item to a person, undecided. Every release has passed a hidden check of it. The channel may send the same request again, so a repeat must be safe.

## One order, from request to live

1. `submit_order` stores the order and answers at once. The work runs behind it.
2. Stages run in order, each with money set aside from the order's $1. Discovery, practice, judge, build, gate.
3. The gate releases a version only when the hidden checks pass. If not, the examiner looks at the red ones again. It corrects a check that is wrong. For the others the builder hears which rule it misread, never the check, and tries again
   while the order has money.
4. The version gets its own copy of the code, starts beside any older one, and is checked for health.
5. One database transaction makes it live. What was waiting for it goes to it.
6. The harness reports to Sim Hours: `mark_build_complete` for a first build, `report_change_live` for a change.

**A change is the same path, but nothing starts from zero.** The mold is amended: only the rules and cases that are different are written again, and code
looks for old numbers that were left behind. The examiner corrects its checks and adds some for the new limits, while the builder already works. The
builder gets `CHANGE.md`, with each rule before and now. Every check runs, also the old ones that still hold.

**After each step the result is kept in the store.** A harness that stops halfway goes on with the step it was at, and pays for nothing twice.

## Who may see what

| | Factory token | App token | Hidden checks | Other orders |
| --- | --- | --- | --- | --- |
| Harness | yes | yes | yes | yes |
| Builder agent | no | no | **no** | no |
| Judge (Opus) | no | no | yes, it writes them | no |
| Product, once live | no | yes | no | no |

The builder's box holds only the product's own folder, so it cannot reach the checks, the tokens, `twin/` or `traces/`. In the sandbox's image the
builder is the user `builder`, who cannot open our folders, read our settings or see the key. `sandbox/check.sh` shows it there. It is not cut off from the network, which the
sandbox itself limits. A live product
gets a short list of settings from us, and none of our keys except the one for reading messages.

## Where the records go

| Record | Where | In git |
| --- | --- | --- |
| How things are now | `var/harness.db` | No |
| How they got there, one line per event | `traces/live/<product>.jsonl` for real runs, `traces/mock/<run>/` for our mock | Yes |
| The score of a mock run | `traces/mock/<run>/report.json` | Yes |
| In Sim Hours' sandbox | The folder it gives in `SIMHOURS_WORKDIR` | Only what we push |

`ledger/`, `deliveries/`, `RELEASES.md`, `RESULTS.md` and `CLAIMS.md` are written by `scripts/make_records.py` from the store.
