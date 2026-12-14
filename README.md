# Verified Delivery Harness

TRP2 Delivery Challenge III (Week 2). A system that takes a client's request for an app, asks the client's people what it needs
to know, has agents build the app, releases it only when hidden checks pass, and then serves the app's live traffic.

**State on 14 December 2026:** the front door works in our own tests. It takes orders, passes live traffic to a product and
switches versions without losing a delivery. It passes our own mock of the contract check. It has not met Sim Hours, where
Week 2 is not open to our account yet. Discovery, builders, the examiner and the release gate
do not exist, so it cannot build an app.

It is a system for any client. Halden Trail, the course's worked example, is our practice client and appears only in `twin/` and
the tests. [planning/UNDERSTANDING.md](planning/UNDERSTANDING.md) explains the whole project on one page.

| Where | What |
| --- | --- |
| [harness/](harness/) | The harness: front door, stored orders and deliveries, traffic channel, first contact |
| [twin/](twin/) | Our mock of Sim Hours, with what is from the brief and what is a guess |
| [planning/](planning/) | `UNDERSTANDING`, `PLAN`, `DESIGN`, `ARCHITECTURE`, `FAILURES` and `DISCOVERY` |
| [routing/](routing/) | The models the Week 1 router may use in the build stage, their prices and settings |
| [traces/](traces/) | What happened in each run, one line per event |
| [research/](research/) | Notes from primary sources, each with its links |
| [experiments/](experiments/) | Small runs that settle a question, with their results |

Every order may spend at most $1 on models (`ORDER_BUDGET_USD`). A stage that could pass it does not start.

`docs/` holds the course briefs and stays out of git. Keys go in `.env`; see `.env.example`.

## Set up and test

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest                # about 4 minutes, most of it the mock's shifts
.venv/bin/python -m twin contract-check   # plays our mock of Sim Hours against the harness
.venv/bin/python scripts/plant_bugs.py    # puts one bug at a time in a copy; the tests must catch each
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

No outside code is in this repository yet. Anything reused later is named here, with our own parts marked.
