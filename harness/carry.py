"""Starts an order from what an earlier run of the same order already paid for. Only for our own rehearsals: Sim Hours gives every run new orders."""

import shutil
import subprocess
from pathlib import Path

from .judge import CheckSuite
from .orders import OrderRun, RestartablePipeline
from .store import Order, Store


def starting_from(earlier: Path, pipeline: RestartablePipeline, *, products_dir: Path) -> RestartablePipeline:
    async def carried(run: OrderRun) -> None:
        if run.mold() is None:
            carry_over(run, earlier, products_dir)
        await pipeline(run)

    return carried


def carry_over(run: OrderRun, earlier: Path, products_dir: Path) -> None:
    store = Store(earlier / "harness.db")
    try:
        if (before := _same_order(store, run.order)) is None:
            return
        for answered in store.answers(before):
            run.keep_answer(answered)
        if mold := store.mold(before):
            run.keep_mold(mold.model_copy(update={"product_id": run.order.product_id, "order_id": run.order.order_id}))
        if samples := store.kept(before, "samples"):
            run.keep("samples", samples)
        if suite := store.kept(before, "suite"):
            run.keep("suite", CheckSuite(**suite | {"product_id": run.order.product_id}).model_dump())
        old_repo, repo = earlier / "repos" / before.product_id, products_dir / run.order.product_id
        if not repo.exists() and old_repo.exists():
            shutil.copytree(old_repo, repo)
        if build := store.kept(before, "build"):
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=old_repo, capture_output=True, text=True, check=True).stdout.strip()
            subprocess.run(["git", "reset", "-q", "--hard", build["commit"] or head], cwd=repo, check=True)
            run.keep("build", {k: build[k] for k in ("prompt", "commit", "problem", "passed")})
    finally:
        store.close()


def _same_order(store: Store, order: Order) -> Order | None:
    found = [o for product in store.products_ordered() for o in store.orders_of(product)
             if (o.kind, o.client_name, o.request_text) == (order.kind, order.client_name, order.request_text)]
    return found[-1] if found else None
