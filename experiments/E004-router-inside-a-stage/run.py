#!/usr/bin/env python3
"""Can Week 1's router run inside one of our stages? Real Pi 1.8.0 and the real router, in a container with no network.

    python3 experiments/E004-router-inside-a-stage/run.py

The model service is scripted, so this shows how the parts connect. It says nothing about how good a model's work is.
"""

import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTER = HERE.parents[2] / "delivery-challenge-ii" / "router"
FLINT = "openrouter/recursive/flint-v1.1:free"
CASES = {
    "routed, $1 ceiling": ("router/auto", 1, ""),
    "routed, ceiling already too small": ("router/auto", 0.03, ""),
    "routed, the service has no free model": ("router/auto", 1, FLINT.partition("/")[2]),
    "pinned to the strongest": ("anthropic/claude-opus-5-5", 1, ""),
}


def lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")] if path.exists() else []


def run(model: str, ceiling: float, missing: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp).resolve()
        policy = (ROUTER / "policy.yaml").read_text()
        assert policy.count("cost_ceiling_per_task_usd: 2\n") == 1
        (out / "policy.yaml").write_text(policy.replace("cost_ceiling_per_task_usd: 2\n", f"cost_ceiling_per_task_usd: {ceiling}\n"))
        subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{ROUTER}:/router:ro", "-v", f"{HERE}:/e:ro",
                        "-v", f"{out}:/out", "--entrypoint", "sh", "copperline/pi-dev:1.8.0", "/e/stage.sh", model, missing],
                       check=True, timeout=180)
        requests = lines(out / "requests.jsonl")
        records = [r for f in sorted((out / "traces").rglob("*.jsonl")) for r in lines(f)]
        decisions = [r for r in records if r["kind"] == "decision"]
        said = [m["message"] for m in lines(out / "pi.jsonl") if m.get("type") == "message_end" and m["message"]["role"] == "assistant"]
        return {
            "product_tests": (out / "verdict").read_text().strip(),
            "models_asked": [r["model"] + (" (refused)" if r["refused"] else "") for r in requests],
            "paths": sorted({r["path"] for r in requests}),
            "every_call_used_the_gateway_key": bool(requests) and all(r["gateway_key_used"] for r in requests),
            "router_decisions": len(decisions),
            "rules_fired": sorted({rule if isinstance(rule, str) else rule["id"] for r in decisions for rule in r["policy"]["fired"]}),
            "cost_in_the_routers_records_usd": round(sum((r.get("actual") or {}).get("usd") or 0 for r in decisions), 6),
            "cost_in_pis_own_output_usd": round(sum(m["usage"]["cost"]["total"] for m in said), 6),
            "pi_exit_code": int((out / "exit").read_text()),
            "pi_stderr": (out / "pi.err").read_text().strip()[-300:],
            "last_message": {k: said[-1].get(k) for k in ("stopReason", "errorMessage")} if said else None,
        }


if __name__ == "__main__":
    result = {name: run(*case) for name, case in CASES.items()}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
