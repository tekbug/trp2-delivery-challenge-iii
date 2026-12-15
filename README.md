# Verified Delivery Harness

TRP2 Delivery Challenge III (Week 2). A system that takes a client's request for an app, asks the client's people what it needs
to know, has agents build the app, releases it only when hidden checks pass, and then serves the app's live traffic.

**State on 15 December 2026:** the front door works in our own tests. It takes orders, passes live traffic to a product and
switches versions without losing a delivery. It passes our own mock of the contract check. It has not met Sim Hours, where
Week 2 is not open to our account yet. The model router and the stage runner are ready, and have made small real builds on their own (E008, E009).
Discovery finds our practice client's rules and writes down who said each (E010). The standalone product base (`harness/base/`), repo scaffolder (`products.py`), process manager (`deploy.py`), and build pipeline (`pipeline.py`) now build a real app in Docker (`vdh/pi-builder:1.8.0`) through the router, start it, health-check it, and serve live traffic ($0.365 total in E011). The Opus examiner, hidden checks, release gate (3.5) and live change orders (Step 4) are next.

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
.venv/bin/python scripts/router_report.py <folder>   # one line per build: cost, refused calls, switches, cache
```

## Connect it to Sim Hours

1. Open the tunnel and leave it open. Its address lasts only as long as it runs.

   ```bash
   cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8080
   ```

2. **Wait a minute before opening the address or giving it to anyone.** Looked up too early, it can stay unreachable (E002).
3. In Sim Hours, under My agents, register a Harness (Factory contract v1) with that address followed by `/mcp`.
4. Put the secret in `.env` as `SIMHOURS_REGISTRATION_SECRET`. Sim Hours shows it once.
5. Start the harness. It can be stopped and started again while the tunnel stays open.

   ```bash
   caffeinate -is .venv/bin/python -m harness contract-check
   ```

6. Play the contract check. What the world offered is saved in `var/contact/`, without tokens.

| Mode | What it does with an order |
| --- | --- |
| `contract-check` | Records the world's tools, then releases a stand-in that takes no action and answers `deferred`. Only for the contract check: on Halden Trail it would waste one of three runs |
| `look` | Records the world's tools, then waits |

## Credits

`router/` began as our own router from Week 1 (Delivery Challenge II), copied on 15 December 2026. What changed since then is listed in
[planning/ROUTER.md](planning/ROUTER.md). It uses one package, [`yaml`](https://www.npmjs.com/package/yaml), and runs inside
[Pi](https://github.com/earendil-works/pi). No other outside code is in this repository. Anything reused later is named here.
