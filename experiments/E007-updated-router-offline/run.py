#!/usr/bin/env python3
"""Does the updated router hold up inside the real Pi when models fail, money runs out or the conversation grows?

    .venv/bin/python experiments/E007-updated-router-offline/run.py

No network, scripted answers, no cost. The prices are the real ones, so the dollars are what these tokens would cost.
"""

import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTER = HERE.parents[1] / "router"
FREE, PAID, NEON = "z-ai/glm-5.3:free", "z-ai/glm-5.3", "google/gemini-4-neon"


def lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")] if path.exists() else []


def run(memory: Path, env: dict[str, str] | None = None, **models: object) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp).resolve()
        extra = [a for k, v in (env or {}).items() for a in ("-e", f"{k}={v}")]
        subprocess.run(["docker", "run", "--rm", "--network", "none", *extra, "-v", f"{ROUTER}:/router:ro", "-v", f"{HERE}:/e:ro",
                        "-v", f"{out}:/out", "-v", f"{memory}:/memory", "--entrypoint", "sh", "copperline/pi-dev:1.8.0",
                        "/e/stage.sh", json.dumps(models)], check=True, timeout=180)
        asked = lines(out / "requests.jsonl")
        records = [r for f in sorted((out / "traces").glob("*.jsonl")) for r in lines(f)]
        said = [m["message"] for m in lines(out / "pi.jsonl") if m.get("type") == "message_end" and m["message"]["role"] == "assistant"]
        compactions = [r for r in records if r["kind"] == "compaction"]
        after = next((a for a in asked if "has already started in this workspace" in a["first_user_message"]), None)
        return {
            "product_tests": (out / "verdict").read_text().strip(),
            "pi_exit": int((out / "exit").read_text()),
            "asked": [f"{a['model'].split('/')[1]} {a['status']}" for a in asked],
            "rules": [r["decision"]["rule"] for r in records if r["kind"] == "decision" and "rule" in r["decision"]],
            "refused": [f"{r['model'].split('/')[-1]} {r['tool']}" for r in records if r["kind"] == "refused_change"],
            "stopped": [{k: r[k] for k in ("by", "spent_usd", "prompt_usd", "ceiling_usd")} for r in records if r["kind"] == "stopped"],
            "compactions": [{"tokens_before": c["tokensBefore"], "written_by": c["written_by"], "usd": c["usage"]["usd"]} for c in compactions],
            "prompt_sizes": [a["prompt"] for a in asked],
            "after_compaction_the_model_sees": after and after["first_user_message"][:1500],
            "cost_router_usd": round(sum(r["actual"]["usd"] for r in records if r.get("actual")), 6),
            "cost_pi_usd": round(sum(m["usage"]["cost"]["total"] for m in said), 6),
            "last_message": {k: said[-1].get(k) for k in ("stopReason", "errorMessage")} if said else None,
            "stderr": (out / "pi.err").read_text().strip()[-300:],
        }


def alone(**kwargs) -> dict:
    with tempfile.TemporaryDirectory() as memory:
        return run(Path(memory).resolve(), **kwargs)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as shared:
        first, second = (run(Path(shared).resolve(), fail={FREE: 429}) for _ in range(2))
    result = {
        "everything works": alone(),
        "free GLM is busy, first task": first,
        "free GLM is busy, second task with the same memory": second,
        "free GLM does not exist": alone(fail={FREE: 404}),
        "both GLMs are down": alone(fail={FREE: 429, PAID: 503}),
        "Neon is down": alone(fail={NEON: 503}),
        "only 3 cents left of the order": alone(env={"ROUTER_CEILING_USD": "0.03"}, reads=3),
        "a long conversation, shortened at 40,000 tokens": alone(env={"SHORTEN_AT": "40000"}, reads=8),
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    for name, r in result.items():
        print(f"\n## {name}")
        for k, v in r.items():
            if v not in ([], None, ""):
                print(f"  {k}: {v}")
