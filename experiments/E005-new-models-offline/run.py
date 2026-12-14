#!/usr/bin/env python3
"""Do this week's models work in the Week 1 router with the settings in settings/? No network, scripted answers, no cost.

    python3 experiments/E005-new-models-offline/run.py

It shows what Pi SENDS. Whether OpenRouter and Google accept it, and whether caching then works, needs a paid call.
"""

import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROUTER = ROOT.parent / "delivery-challenge-ii" / "router"


def lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")] if path.exists() else []


def run(settings: dict) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp).resolve()
        (out / "models.json").write_text(json.dumps(settings))
        subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{ROUTER}:/router:ro", "-v", f"{HERE / 'settings'}:/routing:ro",
                        "-v", f"{HERE}:/e:ro", "-v", f"{out}:/out", "--entrypoint", "sh", "copperline/pi-dev:1.8.0",
                        "/e/stage.sh", "/out/models.json"], check=True, timeout=180)
        requests = lines(out / "requests.jsonl")
        decisions = [r for f in sorted((out / "traces").rglob("*.jsonl")) for r in lines(f) if r["kind"] == "decision"]
        said = [m["message"] for m in lines(out / "pi.jsonl") if m.get("type") == "message_end" and m["message"]["role"] == "assistant"]
        return {
            "product_tests": (out / "verdict").read_text().strip(),
            "models_asked": [r["model"] for r in requests],
            "cache_marks_per_call": [r["cache_marks"] for r in requests],
            "provider_setting": {r["model"]: r["provider"] for r in requests},
            "reasoning_setting": {r["model"]: r["reasoning"] for r in requests},
            "rules_fired": sorted({rule for r in decisions for rule in r["policy"]["fired"]}),
            "cost_router_usd": round(sum(r["actual"]["usd"] for r in decisions), 6),
            "cost_pi_usd": round(sum(m["usage"]["cost"]["total"] for m in said), 6),
            "last_message": {k: said[-1].get(k) for k in ("stopReason", "errorMessage")} if said else None,
            "stderr": (out / "pi.err").read_text().strip()[-300:],
        }


def week_1_at_new_prices() -> dict:
    """Week 1's five held-out Best runs: Opus's tokens priced as Neon, Flint's as GLM. A guess: each model counts its own way."""
    used = dict.fromkeys(("input", "cacheRead", "cacheWrite", "output"), 0)
    read = dict(used)
    for file in (ROUTER.parent / "traces" / "heldout").glob("*.jsonl"):
        for r in lines(file):
            into = None
            if r["kind"] == "decision" and r.get("actual"):
                into = used if "opus" in r["decision"]["model"] else read if "flint" in r["decision"]["model"] else None
            for k in into or ():
                into[k] += r["actual"][k]
    prices = json.loads((HERE / "settings" / "prices.json").read_text())["models"]
    price, glm = prices["openrouter/google/gemini-4-neon"]["usd"], prices["openrouter/z-ai/glm-5.3"]["usd"]
    new = used["input"] + used["cacheWrite"]
    output = used["output"] * price["output"]
    per_task = lambda usd: round(usd / 1e6 / 5, 4)  # noqa: E731
    return {"opus_tokens": used, "flint_tokens": read, "glm_usd_per_task": per_task(sum(read[k] * glm[k] for k in read)),
            "neon_usd_per_task_if_caching_works": per_task(new * price["input"] + used["cacheRead"] * price["cacheRead"] + output),
            "neon_usd_per_task_if_it_does_not": per_task((new + used["cacheRead"]) * price["input"] + output)}


if __name__ == "__main__":
    result = {
        "Pi as it comes": run({"providers": {"openrouter": {}}}),
        "with settings/models.json": run(json.loads((HERE / "settings" / "models.json").read_text())),
        "week 1's builds at the new prices": week_1_at_new_prices(),
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=1))
