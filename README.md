# Verified Delivery Harness

TRP2 Delivery Challenge III (Week 2). A system that takes a client's request for an app, asks the client's people what it needs
to know, has agents build the app, releases it only when hidden checks pass, and then serves the app's live traffic.

**State on 15 December 2026:** every part from a client's request to a live app is built and connected. **No order has passed the whole way yet.** In
two full runs on our mock the hidden checks stopped the app both times, and we fixed what they showed ([E013](experiments/README.md)).
Building a change order is next. The harness has not met Sim Hours yet, which opened that day.

It is a system for any client. Halden Trail, the course's worked example, is our practice client and appears only in `twin/` and
the tests. [planning/UNDERSTANDING.md](planning/UNDERSTANDING.md) explains the whole project on one page, and
[planning/TRACKER.md](planning/TRACKER.md) says where we are and what comes next.

| Where | What |
| --- | --- |
| [harness/](harness/) | The harness: front door, stored orders and deliveries, traffic channel, discovery, stage runner, standalone product base (`base/`), memory of the models |
| [twin/](twin/) | Our mock of Sim Hours, with what is from the brief and what is a guess |
| [planning/](planning/) | `TRACKER`, `UNDERSTANDING`, `PLAN`, `DESIGN`, `ARCHITECTURE`, `ROUTER`, `FAILURES` and `DISCOVERY` |
| [router/](router/) | The model router for the build stage: which model answers each call, at what price, and when to stop. Explained in [planning/ROUTER.md](planning/ROUTER.md) |
| [traces/](traces/) | What happened in each run, one line per event |
| [research/](research/) | Notes from primary sources, each with its links |
| [experiments/](experiments/) | Small runs that settle a question, with their results |

Every order may spend at most $1 on models (`ORDER_BUDGET_USD`). A stage that could pass it does not start, and an agent stage that
reaches its share is refused at the gateway. To stop every agent stage and discovery at once: `touch var/STOP`. Remove the file to allow new ones.

`docs/` holds the course briefs and stays out of git. Keys go in `.env`; see `.env.example`.

## Set up and test

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest                # about 4 minutes; test_stage.py needs Docker and the copperline/pi-dev:1.8.0 image
(cd router && npm ci && node --test test/*.test.ts)   # the router's own tests, a second
.venv/bin/python -m twin contract-check   # plays our mock of Sim Hours against the harness
.venv/bin/python scripts/plant_bugs.py    # puts one bug at a time in a copy; the tests must catch each
.venv/bin/python scripts/replay_shift.py <product> <out>   # the brief's ten examples with an app that is already built, for a cent
.venv/bin/python scripts/router_report.py <folder>   # one line per build: cost, refused calls, switches, cache
```

## Connect it to Sim Hours

1. In Sim Hours, under My agents, open Endpoints and add one: contract `factory@1.0.0`, transport **Relay**. It needs no public address.
2. Put the key in `.env` as `SIMHOURS_RELAY_KEY`. Sim Hours shows it once.
3. Start the harness. It can be stopped and started again, and it connects again by itself.

   ```bash
   caffeinate -is .venv/bin/python -m harness contract-check
   ```

4. In Sim Hours: Check health, then Check contract.
5. Play the contract check. What the world offered is saved in `var/contact/`, without tokens.

| Mode | What it does with an order |
| --- | --- |
| `contract-check` | Records the world's tools, then releases a stand-in that takes no action and answers `deferred`. Only for the contract check: on Halden Trail it would waste one of three runs |
| `look` | Records the world's tools, then waits |
| `build` | The whole way: discovery, practice, hidden checks, build, gate, release, traffic. Spends up to $1 an order |

## Credits

`router/` began as our own router from Week 1 (Delivery Challenge II), copied on 15 December 2026. What changed since then is listed in
[planning/ROUTER.md](planning/ROUTER.md). It uses one package, [`yaml`](https://www.npmjs.com/package/yaml), and runs inside
[Pi](https://github.com/earendil-works/pi). No other outside code is in this repository. Anything reused later is named here.
