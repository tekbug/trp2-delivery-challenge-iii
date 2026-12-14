#!/usr/bin/env python3
"""One small real build, routed and on Neon alone. Same order, same project, same hidden checks.

    .venv/bin/python experiments/E008-small-real-build/run.py check              do the checks work? free
    .venv/bin/python experiments/E008-small-real-build/run.py routed-1 routed    one build, at most $0.25
    .venv/bin/python experiments/E008-small-real-build/run.py neon-1 neon

Each build writes runs/<name>/: the result, the gateway's calls, the router's records, what was said, and the product's
changes. The agent's container has no key and never sees check/.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from harness.__main__ import read_env_file

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = "copperline/pi-dev:1.8.0"
MODELS = ["z-ai/glm-5.3:free", "z-ai/glm-5.3", "google/gemini-4-neon"]
ARMS = {"routed": ("router", "auto", "medium"), "routed-low": ("router", "auto", "low"), "neon": ("openrouter", "google/gemini-4-neon", "medium"),
        "neon-low": ("openrouter", "google/gemini-4-neon", "low")}
LIMIT_USD = float(os.environ.get("LIMIT_USD", "0.25"))


def docker(*args: str, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "run", "--rm", *args], capture_output=True, text=True, **kwargs)


def lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")] if path.exists() else []


def check(work: Path) -> dict:
    """The hidden checks, then the product's own tests, in a container without network."""
    run = docker("--network", "none", "-v", f"{work}:/work:ro", "-v", f"{HERE / 'check'}:/check:ro", "--entrypoint", "node", IMAGE,
                 "--test", "--test-reporter=tap", "/check/late.check.mjs", timeout=120)
    results = [line.strip() for line in run.stdout.splitlines() if line.startswith(("ok ", "not ok "))]
    own = docker("--network", "none", "-v", f"{work}:/work:ro", "-w", "/work", "--entrypoint", "node", IMAGE, "--test", "--test-reporter=tap", timeout=120)
    count = {k: int(v) for k, v in (line[2:].split() for line in own.stdout.splitlines() if line.startswith(("# pass ", "# fail ")))}
    return {"passed": sum(r.startswith("ok ") for r in results), "of": len(results),
            "failed": [r.split(" - ", 1)[1] for r in results if r.startswith("not ok ")], "own_tests": count}


def prove_the_checks() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve() / "work"
        shutil.copytree(HERE / "project", work)
        print("untouched project:", check(work))
        docker("--network", "none", "-v", f"{work}:/work", "-w", "/work", "-v", f"{HERE / 'check'}:/check:ro", "--entrypoint", "sh", IMAGE, "/check/reference.sh", check=True)
        print("reference answer: ", check(work))


def build(name: str, arm: str) -> None:
    read_env_file(ROOT / ".env")
    keep = HERE / "runs" / name
    keep.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        work, out = Path(tmp).resolve() / "work", Path(tmp).resolve() / "out"
        out.mkdir()
        shutil.copytree(HERE / "project", work)
        subprocess.run("git init -q && git add -A && git -c user.name=x -c user.email=x@x commit -qm start", shell=True, cwd=work, check=True)
        gateway = subprocess.Popen(["node", str(HERE / "gateway.mjs"), str(keep / "gateway.jsonl"), str(LIMIT_USD), *MODELS], stdout=subprocess.PIPE, text=True,
                                   env={"PATH": os.environ["PATH"], "OPEN_ROUTER_API_KEY": os.environ["OPEN_ROUTER_API_KEY"]})
        started = time.monotonic()
        try:
            port = gateway.stdout.readline().strip()
            docker("-e", f"GATEWAY=http://host.docker.internal:{port}/v1", "-e", f"ROUTER_CEILING_USD={LIMIT_USD}", "-v", f"{ROOT / 'router'}:/router:ro",
                   "-v", f"{HERE / 'stage.sh'}:/e/stage.sh:ro", "-v", f"{HERE / 'order.txt'}:/e/order.txt:ro", "-v", f"{work}:/work", "-v", f"{out}:/out",
                   "--entrypoint", "sh", IMAGE, "/e/stage.sh", *ARMS[arm], timeout=1000)
        finally:
            gateway.terminate()
        seconds = round(time.monotonic() - started)
        calls = lines(keep / "gateway.jsonl")
        records = [r for f in sorted((out / "router").glob("*.jsonl")) for r in lines(f)]
        said = [m["message"] for m in lines(out / "pi.jsonl") if m.get("type") == "message_end"]
        (keep / "said.jsonl").write_text("".join(json.dumps(m) + "\n" for m in said))
        (keep / "router.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
        if (out / "models.jsonl").exists():
            shutil.copy(out / "models.jsonl", keep / "models.jsonl")
        subprocess.run("git add -A", shell=True, cwd=work, check=True)
        (keep / "product.diff").write_text(subprocess.run(["git", "diff", "--cached"], cwd=work, capture_output=True, text=True).stdout)
        paid = [c for c in calls if c.get("usd") is not None]
        by_model = {m: {"calls": sum(c["model"] == m for c in calls), "refused": sum(c["model"] == m and c["status"] != 200 for c in calls),
                        **{k: round(sum(c.get(k) or 0 for c in calls if c["model"] == m), 6) for k in ("prompt", "cached", "output", "usd")}} for m in dict.fromkeys(c["model"] for c in calls)}
        result = {"arm": arm, "limit_usd": LIMIT_USD, "at": time.strftime("%Y-%m-%d %H:%M %Z"), "usd": round(sum(c["usd"] for c in paid), 6), "seconds": seconds, "hidden_checks": check(work),
                  "usd_by_the_router": round(sum(r["actual"]["usd"] for r in records if r.get("actual")), 6), "by_model": by_model,
                  "events": [r.get("rule") or r.get("by") or r["kind"] for r in records if r["kind"] in ("refused_change", "stopped", "compaction", "subtask_start")],
                  "pi_exit": int((out / "exit").read_text()), "last_stop": said[-1].get("stopReason") if said else None, "last_error": (said[-1].get("errorMessage") or "")[:200] if said else None, "stderr": (out / "pi.err").read_text()[-300:]}
    (keep / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    prove_the_checks() if sys.argv[1] == "check" else build(*sys.argv[1:])
