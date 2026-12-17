# Verified Delivery Harness

TRP2 Delivery Challenge III (Week 2). A system that takes a client's request for an app, asks the client's people what it needs
to know, has agents build the app, releases it only when hidden checks pass, and then serves the app's live traffic.

**State on 17 December 2026:** the whole path has worked once on a real run, from a client's request to a live app and a change of its rules in the middle of the shift:
93 of 100. It was not fully automatic: a person stepped in five times ([E015](experiments/README.md)). A second real run that nobody touched got 80: the app was built and live with no help, and the
change never went live ([E019](experiments/README.md)). Between the two, the harness has taken an invented client in another trade from request to a
changed app twice with nobody touching it, the second time inside the sandbox's image: 36 and then 42 of 42 tickets right ([E018](experiments/README.md)). Since then it also finds and builds scheduled jobs, looks again at a
red check before it pays for a repair, and gives what waits to a person when a change fails ([E020, E021](experiments/README.md)).

How it works is in [DESIGN.md](DESIGN.md), on two pages. It is a system for any client. Halden Trail, the course's worked example, is our practice client and appears only in `twin/` and
the tests. [planning/UNDERSTANDING.md](planning/UNDERSTANDING.md) explains the whole project on one page, and
[planning/TRACKER.md](planning/TRACKER.md) says where we are and what comes next.

| Where | What |
| --- | --- |
| [harness/](harness/) | The harness: front door, stored orders and deliveries, traffic channel, discovery, stage runner, standalone product base (`base/`), memory of the models |
| [twin/](twin/) | Our mock of Sim Hours. It answers in the shapes and at the speed of the real run |
| [ledger/](ledger/), [deliveries/](deliveries/), [RELEASES.md](RELEASES.md), [RESULTS.md](RESULTS.md), [CLAIMS.md](CLAIMS.md) | What happened, what it cost and what we claim. Written by `scripts/make_records.py`. A person writes only [records/](records/) |
| [conversations/](conversations/) | The questions, the answers and the rules of each product |
| [planning/](planning/) | `TRACKER`, `UNDERSTANDING`, `PLAN`, `DESIGN`, `ARCHITECTURE`, `ROUTER`, `FAILURES` and `DISCOVERY` |
| [router/](router/) | The model router for the build stage: which model answers each call, at what price, and when to stop. Explained in [planning/ROUTER.md](planning/ROUTER.md) |
| [traces/](traces/) | What happened in each run, one line per event |
| [research/](research/) | Notes from primary sources, each with its links |
| [experiments/](experiments/) | Small runs that settle a question, with their results |

Every order may spend at most $1.50 on models (`ORDER_BUDGET_USD`, raised from $1 on 18 December, the user's decision). A stage that could pass it does not start, and an agent stage that
reaches its share is refused at the gateway. To stop every agent stage and discovery at once: `touch var/STOP`. Remove the file to allow new ones.

`docs/` holds the course briefs and stays out of git. Keys go in `.env`; see `.env.example`.

## Start it

Needs Python 3.12, Docker, and the keys named in `.env.example`.

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd router && npm ci)
docker build -t copperline/pi-dev:1.8.0 - < harness/box/pi-dev.Dockerfile   # Pi 1.8.0
docker build -t vdh/pi-builder:1.8.0 harness/box                            # and Python, for the builder
.venv/bin/python -m harness build    # the front door, over the relay or https, whichever has its secret in .env
```

As one container, the way the client runs it in their sandbox, with no Docker inside:

```bash
sandbox/build.sh                     # makes vdh/harness:sandbox for linux/amd64
.venv/bin/python -m twin contract-check --harness contract-check --sandbox    # tries it, for free
```

## Coding harness and models

| | What | For |
| --- | --- | --- |
| Coding harness | [Pi](https://github.com/earendil-works/pi) 1.8.0, with our router as its extension | Every build and every repair |
| Model | GLM 5.3, paid (`z-ai/glm-5.3`), with the free one as a backup in builds | Asking people, trying services, reading code, reading live messages |
| Model | Gemini 4 Neon (`google/gemini-4-neon`) | Writing the mold, writing and repairing code |
| Model | Claude Opus 5.5 (`claude-opus-5-5`) | The hidden checks. It never builds |

## Test it

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest                # about 5 minutes; test_stage.py needs Docker and the images above
sandbox/check.sh                          # the stage tests again, inside the sandbox's image
(cd router && npm ci && node --test test/*.test.ts)   # the router's own tests, a second
.venv/bin/python -m twin contract-check   # plays our mock of Sim Hours against the harness
.venv/bin/python scripts/make_records.py  # writes the ledger, deliveries, releases, results and claims; --check finds one that drifted
.venv/bin/python scripts/replay_shift.py <product> <out>   # the brief's ten examples with an app that is already built, for a cent
.venv/bin/python scripts/router_report.py <folder>   # one line per build: cost, refused calls, switches, cache
```

## Credits

Everything here is ours, made for this course with Claude Code as our assistant, except:

| What | From | Where |
| --- | --- | --- |
| The model router | Our own, from Week 1 (Delivery Challenge II), copied on 15 December 2026. [planning/ROUTER.md](planning/ROUTER.md) lists what changed since | [router/](router/) |
| The coding agent | [Pi](https://github.com/earendil-works/pi) 1.8.0, installed from npm, not copied | Runs in the builder's box |
| Packages | Those in [requirements.txt](requirements.txt), and [`yaml`](https://www.npmjs.com/package/yaml) for the router | Installed, not copied |

In a product's repository, `base/` is ours and the same for every client. Its rules, handling and tests are written by the agent.
