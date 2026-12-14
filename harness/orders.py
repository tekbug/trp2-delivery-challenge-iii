"""Run each order in the background, one at a time per product, and pick it up again after a restart."""

import asyncio
import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable, Iterator
from contextlib import contextmanager

from .contract import OrderState, Release
from .store import Caps, Order, StageWork, Store, secrets_of

log = logging.getLogger("harness.orders")


class OrderRun:
    """What a pipeline may do to its order: say where it is, run a stage, and put a release live."""

    def __init__(self, order: Order, store: Store, caps: Caps = Caps()):
        self.order = order
        self._store = store
        self._caps = caps

    def at(self, state: OrderState, stage: str = "", note: str = "") -> None:
        self._store.set_order_state(self.order, state, stage, note)

    @contextmanager
    def stage(self, stage: str, *, harness: str, model: str, most_usd: float) -> Iterator[StageWork]:
        """The only way to spend model money. It refuses to start when the stage could take the order over its cap."""
        row = self._store.begin_stage(self.order, stage, harness, model, most_usd, self._caps)
        work = StageWork()
        try:
            yield work
        except BaseException as e:
            work.outcome, work.note = "failed", work.note or type(e).__name__
            raise
        finally:
            self._store.finish_stage(self.order, row, work)

    def go_live(self, release: Release, url: str) -> None:
        self._store.switch_live(self.order, release, url)


# A pipeline returns once the release is live. It may be started again from the top, so it must be safe to repeat.
Pipeline = Callable[[OrderRun], Awaitable[None]]


class OrderRunner:
    def __init__(self, store: Store, pipeline: Pipeline, caps: Caps = Caps()):
        self.store = store
        self.pipeline = pipeline
        self.caps = caps
        self._tasks: set[asyncio.Task[None]] = set()
        self._turn: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    def start(self, order: Order) -> None:
        task = asyncio.create_task(self._run(order))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    def resume(self) -> None:
        for order in self.store.unfinished_orders():
            self.start(order)

    async def close(self) -> None:
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    async def _run(self, order: Order) -> None:
        async with self._turn[order.product_id]:
            run = OrderRun(order, self.store, self.caps)
            try:
                await self.pipeline(run)
                run.at("live", "done")
            except Exception as e:
                message = without_secrets("; ".join(causes(e)), order)
                log.error("order %s failed: %s", order.order_id, message)
                run.at("failed", self.store.order(order.run_id, order.order_id).stage, message[:500])


def causes(e: BaseException) -> list[str]:
    """The MCP client wraps its errors in groups, whose own message says only that something failed."""
    if isinstance(e, BaseExceptionGroup):
        return list(dict.fromkeys(c for inner in e.exceptions for c in causes(inner)))
    return [f"{type(e).__name__}: {e}"]


def without_secrets(text: str, order: Order) -> str:
    for secret in filter(None, secrets_of(order)):
        text = text.replace(secret, "[hidden]")
    return text
