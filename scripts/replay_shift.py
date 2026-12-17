"""Play a mock shift with an app that is already built. Costs only what the app itself spends on reading messages.

    python scripts/replay_shift.py <product folder> <folder for the report> [--scenario examples] [--minutes 3]
"""

import argparse
import asyncio
import json
import logging
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.__main__ import read_env_file  # noqa: E402
from harness.contract import Release  # noqa: E402
from harness.deploy import ProcessManager  # noqa: E402
from harness.door import FrontDoor, Identity  # noqa: E402
from harness.pipeline import DEFAULT_LIVE_MODELS, for_the_world  # noqa: E402
from harness.relay import Relay  # noqa: E402
from harness.serve import serving  # noqa: E402
from harness.store import Caps, Store  # noqa: E402
from harness.world import entering  # noqa: E402
from twin.__main__ import SCENARIOS, say, summary  # noqa: E402
from twin.relay import RelayServer  # noqa: E402
from twin.run import Run  # noqa: E402

OPENROUTER_URL = "https://openrouter.ai/api/v1"


async def main(args: argparse.Namespace) -> int:
    read_env_file(ROOT / ".env")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        repo = work / "repo"
        shutil.copytree(args.product, repo, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        deployer = ProcessManager(work / "products")
        store = Store(work / "harness.db", work / "traces")

        async def deploy(run) -> None:
            if run.order.kind == "change":
                raise RuntimeError("a kept app cannot be changed, so this change fails")
            world = run.order.world
            deployed = await deployer.start(
                product_id=run.order.product_id, version="1", repo_path=repo, world_mcp_url=world.mcp_url, app_token=world.app_token,
                model_url=OPENROUTER_URL, model_key=os.environ["OPEN_ROUTER_API_KEY"], model_names=DEFAULT_LIVE_MODELS)
            release = Release(product_id=run.order.product_id, version="1", repo_url=f"file://{args.product}", notes="A kept app, replayed.",
                              commit_sha=subprocess.run(["git", "-C", args.product, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
            run.go_live(release, deployed.url)
            async with entering(world.mcp_url, world.factory_token) as factory:
                await factory.call("mark_build_complete", order_id=run.order.order_id, release=for_the_world(release))

        sim = RelayServer(secrets.token_hex(24))
        door = FrontDoor(secret=sim.key, store=store, pipeline=deploy, caps=Caps(), identity=Identity(harnesses=["replay"], models=list(DEFAULT_LIVE_MODELS)))
        try:
            async with serving(sim.app) as url, door.working():
                relaying = asyncio.create_task(Relay(door, f"{url}/mcp", sim.key).run())
                try:
                    report = await Run(SCENARIOS[args.scenario], sim, shift_s=args.minutes * 60, slow=args.slow, order_note=say).play()
                finally:
                    relaying.cancel()
                    await asyncio.gather(relaying, return_exceptions=True)
        finally:
            await deployer.close()
            store.close()
        args.out.mkdir(parents=True, exist_ok=True)
        steps = [json.loads(line) for trace in (work / "products").rglob("steps-v*.jsonl") for line in trace.read_text().splitlines()]
        report["reader_usd"] = round(sum((s.get("detail") or s).get("cost_usd") or 0 for s in steps), 6)
        (args.out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        (args.out / "steps.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in steps))
        for log in (work / "products").rglob("output-v*.log"):
            shutil.copy(log, args.out / log.name)
    print(f"\nREPLAY of {args.scenario} on a kept app, {time.strftime('%Y-%m-%d %H:%M')}: {'PASSED' if report['passed'] else 'NOT PASSED'}, "
          f"${report['reader_usd']:.4f} of reading\n\n{summary(report)}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("product", type=lambda p: Path(p).resolve())
    parser.add_argument("out", type=Path)
    parser.add_argument("--scenario", choices=list(SCENARIOS), default="examples")
    parser.add_argument("--minutes", type=float, default=3)
    parser.add_argument("--slow", type=float, default=1, help="how many times as long as in the real run the services take to answer; 0 is at once")
    logging.basicConfig(level=logging.WARNING)
    sys.exit(asyncio.run(main(parser.parse_args())))
