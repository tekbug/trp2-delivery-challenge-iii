"""Start the harness.

    python -m harness look             record the world's tools when an order arrives, then wait
    python -m harness contract-check   the same, then release a stand-in that takes no action

Settings come from the environment, or from `.env` beside this repository.
"""

import argparse
import asyncio
import logging
import os
import sys
from pathlib import Path

import uvicorn

from .contact import contract_check, look, stand_in
from .door import FrontDoor
from .serve import serving
from .store import Store

ROOT = Path(__file__).resolve().parent.parent


def read_env_file(path: Path) -> None:
    """What is already in the environment wins."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        name, separator, value = line.strip().partition("=")
        if separator and not name.startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("'\""))


async def serve(mode: str) -> None:
    secret = os.environ.get("SIMHOURS_REGISTRATION_SECRET", "")
    if not secret:
        sys.exit("SIMHOURS_REGISTRATION_SECRET is not set. Sim Hours shows it once, when you register the harness.")
    port = int(os.environ.get("PORT") or 8080)
    work = Path(os.environ.get("SIMHOURS_WORKDIR") or ROOT / "var")
    store = Store(work / "harness.db")
    async with serving(stand_in) as stand_in_url:
        pipeline = look(work / "contact") if mode == "look" else contract_check(work / "contact", stand_in_url)
        door = FrontDoor(secret=secret, store=store, pipeline=pipeline)
        server = uvicorn.Server(uvicorn.Config(door.app, host=os.environ.get("HOST") or "127.0.0.1", port=port,
                                               log_level="info"))
        async with door.working():
            await server.serve()
    store.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python -m harness", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["look", "contract-check"])
    chosen = parser.parse_args().mode
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    read_env_file(ROOT / ".env")
    asyncio.run(serve(chosen))
