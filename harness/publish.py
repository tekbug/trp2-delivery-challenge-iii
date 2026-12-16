"""Sends what the harness made to GitHub after a run: each product's repository, and the hidden checks to a repository of their own.

    python -m harness.publish [<product_id> ...]

It runs after the last release, so no agent that builds can meet the checks there. It needs the GitHub App of .env.example.
"""

import asyncio
import os
import subprocess
import sys
from pathlib import Path

from .home import Byline, GitHubHome, Home, home_from_env
from .store import Store

CHECKS = "hidden-checks"


def commit_checks(folder: Path, product_id: str, version: str, byline: Byline) -> None:
    if not (folder / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=folder, check=True)
    subprocess.run(["git", "add", "-A", f"{product_id}/v{version}"], cwd=folder, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=folder).returncode:
        byline.commit(folder, f"checks: version {version} of {product_id}, what its gate saw and the planted bugs")


async def publish(store: Store, home: Home, work: Path, products: list[str]) -> list[str]:
    """Every commit of a product keeps the name and the day it was made with: nothing is written again to look better."""
    sent = []
    for product_id in products:
        by = await home.prepare(product_id, "An app built by the Verified Delivery Harness")
        repo = work / "repos" / product_id
        await home.push(product_id, repo)
        for released in store.released(product_id):
            store.repository_is_at(product_id, home.url(product_id, repo))
            if (work / "checks" / product_id / f"v{released['version']}").exists():
                commit_checks(work / "checks", product_id, released["version"], Byline(by.name, by.email, released["run_id"], released["order_id"]))
        sent.append(home.url(product_id, repo))
    await home.prepare(CHECKS, "The hidden checks of the Verified Delivery Harness, published after the runs they judged")
    await home.push(CHECKS, work / "checks")
    return [*sent, home.url(CHECKS, work / "checks")]


async def main(products: list[str]) -> None:
    from .__main__ import ROOT, read_env_file

    read_env_file(ROOT / ".env")
    home = home_from_env({k: v for k, v in os.environ.items() if k != "SIMHOURS_GIT_REMOTE"})
    if not isinstance(home, GitHubHome):
        sys.exit("GITHUB_APP_ID, GITHUB_APP_KEY_FILE and GITHUB_OWNER are not set, so there is nowhere to send anything.")
    store = Store(ROOT / "var" / "harness.db")
    try:
        print("\n".join(await publish(store, home, ROOT / "var", products or [p for p in store.products_ordered() if store.released(p)])))
    finally:
        store.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
