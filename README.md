# Verified Delivery Harness

TRP2 Delivery Challenge III (Week 2). A system that takes a client's request for an app, asks the client's people what it needs
to know, has agents build the app, releases it only when hidden checks pass, and then serves the app's live traffic.

**State on 14 December 2026:** planning. The only code is experiment E001. There is no harness to run yet.

| Where | What |
|---|---|
| [planning/PLAN.md](planning/PLAN.md) | What we build, in what order, and the open decisions |
| [research/](research/) | Notes from primary sources, each with its links |
| [experiments/](experiments/) | Small runs that settle a question, with their results |

`docs/` holds the course briefs and stays out of git. Keys go in `.env`; see `.env.example`.

## Run the experiment

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python experiments/E001-front-door/probe.py
```

## Credits

No outside code is in this repository yet. Anything reused later is named here, with our own parts marked.
