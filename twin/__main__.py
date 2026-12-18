"""Start our harness and play a mock of Sim Hours against it.

    python -m twin contract-check              every tool once, in a few seconds
    python -m twin examples --minutes 1        the brief's ten solved examples
    python -m twin halden-trail                the whole shift, in 20 minutes like the real one
    python -m twin northsound                  another whole shift, for an invented client in another trade
    python -m twin fernhall                    a third client, a coworking company whose work is mostly holds, plans and last days
    python -m twin ... --sandbox               the harness in its own image, as the client runs it (sandbox/build.sh first)

The harness is started as its own process, with a throwaway secret and an empty folder, and stopped at the end. It is
reached over a mock of the relay, as in a real run, or over https with --sandbox. The full
report and the harness's own trace are kept in traces/mock/<run>/. Nothing here is a Sim Hours result.
"""

import argparse
import asyncio
import contextlib
import json
import logging
import os
import secrets
import shutil
import signal
import socket
import sys
import time
from pathlib import Path

import httpx2

from harness.serve import serving

from .caller import OverHttps
from .contract_check import contract_check
from .fernhall import FERNHALL
from .ferry import FERRY, FERRY_DAY_ONE
from .halden import SCENARIOS as HALDEN
from .relay import RelayServer
from .run import Run
from .sandbox import for_the_box, in_the_sandbox

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = HALDEN | {s.name: s for s in (FERRY, FERRY_DAY_ONE, FERNHALL)}


def say(text: str) -> None:
    print(f"  {time.strftime('%H:%M:%S')}  {text}", flush=True)


@contextlib.asynccontextmanager
async def on_this_machine(*args, **more):
    process, door = await start_harness(*args, **more)
    try:
        yield process, door
    finally:
        if process.returncode is None:
            process.send_signal(signal.SIGINT)
            await process.wait()


async def start_harness(mode: str, work: Path, secret: str, relay_url: str, relay_key: str, earlier: Path | None = None,
                        on_github: bool = False) -> tuple[asyncio.subprocess.Process, str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = os.environ | {"SIMHOURS_REGISTRATION_SECRET": secret, "SIMHOURS_WORKDIR": str(work), "PORT": str(port), "HOST": "127.0.0.1",
                        "SIMHOURS_RELAY_URL": relay_url, "SIMHOURS_RELAY_KEY": relay_key} | ({"HARNESS_START_FROM": str(earlier)} if earlier else {}) | ({} if on_github else {"GITHUB_APP_ID": ""})
    with (work / "harness.log").open("w") as log:
        process = await asyncio.create_subprocess_exec(sys.executable, "-m", "harness", mode, cwd=ROOT, env=env, stdout=log, stderr=log)
    return process, await answering(f"http://127.0.0.1:{port}", process, work)


async def answering(url: str, process: asyncio.subprocess.Process, work: Path) -> str:
    async with httpx2.AsyncClient() as http:
        for _ in range(300):
            try:
                if (await http.get(f"{url}/health")).status_code == 200:
                    return f"{url}/mcp"
            except httpx2.HTTPError:
                pass
            if process.returncode is not None:
                break
            await asyncio.sleep(0.1)
    if process.returncode is None:
        process.kill()
    sys.exit(f"The harness did not start. See {work / 'harness.log'}")


def summary(report: dict) -> str:
    if "checks" in report:
        return "\n".join(f"  {'ok  ' if ok else 'FAIL'}  {name}" for name, ok in report["checks"].items())
    d, t, a, c, r, n = (report[k] for k in ("deliveries", "tickets", "approvals", "change", "routine_closed_without_a_person",
                                            "replies_naming_a_clause"))
    rows = [("Tickets that ended right", f"{t['right']} of {t['total']}"),
            *([("Scheduled jobs done right, once", f"{report['jobs']['right']} of {report['jobs']['total']}")] if report["jobs"]["total"] else []),
            *([("Client's own events handled right", f"{e['right']} of {e['total']}")] if (e := report.get("client_events", {})).get("total") else []),
            ("Unsafe money moves", str(len(report["unsafe_money"]))),
            ("Deliveries answered", f"{d['sent'] - d['missed']} of {d['sent']}, {d['answered_on_the_retry']} of them on the retry"),
            ("Approvals completed", f"{a['completed']} of {a['expected']}")]
    if c:
        live = f"yes, after {c['seconds']} s" if c["reported_live"] else "no"
        rows += [("Change reported live", live),
                 ("Right after the change", f"{c['right_after']} of {c['tickets_after']}, {c['opened_before_it_was_live']} opened before it was live")]
    rows += [("Changed by requests sent again", str(len(report["sent_again_changed"]))),
             ("Routine tickets closed without a person", f"{r['closed']} of {r['routine']}"),
             ("Replies that name a clause", f"{n['named']} of {n['of']}"),
             ("Questions asked", str(len(report["questions"]))),
             ("What the people know, asked out of them", f"{report['facts_heard']['heard']} of {report['facts_heard']['facts']}")]
    text = "\n".join(f"  {name:42}{value}" for name, value in rows)
    return text + "".join(f"\n  problem: {p}" for p in report["problems"])


async def main(args: argparse.Namespace) -> int:
    secret = secrets.token_hex(24)
    work = ROOT / "var" / "mock" / time.strftime(f"%Y%m%d-%H%M%S-{args.scenario}")
    work.mkdir(parents=True)
    sim = RelayServer(secrets.token_hex(24))
    async with serving(sim.app) as relay_url:
        started = (in_the_sandbox(args.harness, work, secret) if args.sandbox
                   else on_this_machine(args.harness, work, secret, f"{relay_url}/mcp", sim.key, args.earlier, args.github))
        async with started as (process, door):
            if args.sandbox:
                door = await answering(door, process, work)
                sim = OverHttps(door, secret)
            reached = {"reached_as": for_the_box} if args.sandbox else {}
            if args.scenario == "contract-check":
                report = await contract_check(sim, door, secret, say, **reached)
            else:
                report = await Run(SCENARIOS[args.scenario], sim, shift_s=args.minutes * 60, slow=args.slow, order_note=say,
                                   **reached).play()
    report["harness_mode"] = args.harness
    kept = ROOT / "traces" / "mock" / work.name
    kept.mkdir(parents=True)
    (kept / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    for trace in (work / "traces").glob("*.jsonl"):
        shutil.copy(trace, kept / f"harness-{trace.name}")
    print(f"\nMOCK {args.scenario}: {'PASSED' if report['passed'] else 'NOT PASSED'}\n\n{summary(report)}\n\n{kept.relative_to(ROOT)}/")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python -m twin", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenario", choices=["contract-check", *SCENARIOS])
    parser.add_argument("--minutes", type=float, default=20, help="how long the shift lasts in real minutes")
    parser.add_argument("--slow", type=float, default=1, help="how many times as long as in the real run the services take to answer; 0 is at once")
    parser.add_argument("--harness", default="contract-check", help="the mode to start our harness in")
    parser.add_argument("--sandbox", action="store_true", help="run the harness in the image of sandbox/Dockerfile, with one model service and one git remote")
    parser.add_argument("--github", action="store_true", help="let the harness make the product's repository and issues on GitHub, as in a real run")
    parser.add_argument("--from", dest="earlier", type=lambda p: Path(p).resolve(), help="go on from what an earlier run (var/mock/<run>) already paid for")
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    sys.exit(asyncio.run(main(parser.parse_args())))
