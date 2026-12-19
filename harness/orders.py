import asyncio
import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable, Iterator
from contextlib import contextmanager
from typing import Any

from .contract import OrderState, Release
from .mold import Answered, Mold
from .store import Caps, Order, StageWork, Store, secrets_of

log = logging.getLogger("harness.orders")


class OrderRun:
    def __init__(self, order: Order, store: Store, caps: Caps = Caps()):
        self.order = order
        self._store = store
        self._caps = caps

    def at(self, state: OrderState, stage: str = "", note: str = "") -> None:
        self._store.set_order_state(self.order, state, stage, note)

    @contextmanager
    def stage(self, stage: str, *, harness: str, model: str, most_usd: float) -> Iterator[StageWork]:
        work = StageWork(stage_id=self._store.begin_stage(self.order, stage, harness, model, most_usd, self._caps))
        try:
            yield work
        except BaseException as e:
            work.outcome, work.note = "failed", work.note or type(e).__name__
            raise
        finally:
            self._store.finish_stage(self.order, work)

    def spent(self, work: StageWork, usd: float) -> None:
        self._store.note_spent(work.stage_id, usd)

    def left_usd(self) -> float:
        return self._store.left_usd(self.order, self._caps)

    def answers(self) -> list[Answered]:
        return self._store.answers(self.order)

    def keep_answer(self, answered: Answered) -> None:
        self._store.add_answer(self.order, answered)

    def mold(self) -> Mold | None:
        return self._store.mold(self.order)

    def keep_mold(self, mold: Mold) -> None:
        self._store.add_mold(self.order, mold)

    def mold_before(self) -> Mold | None:
        return self._store.newest_mold(self.order.product_id, but_of=self.order)

    def keep(self, name: str, body: Any) -> None:
        self._store.keep(self.order, name, body)

    def kept(self, name: str) -> Any:
        return self._store.kept(self.order, name)

    def kept_before(self, name: str) -> Any:
        return self._store.kept_before(self.order, name)

    def while_live(self) -> "OrderRun":
        return WhileLive(self.order, self._store, self._caps)

    def go_live(self, release: Release, url: str) -> None:
        self._store.switch_live(self.order, release, url)


class WhileLive(OrderRun):
    """An order whose version is live while the harness repairs it: what the repair does shows, and the order stays live."""

    def at(self, state: OrderState, stage: str = "", note: str = "") -> None:
        super().at("live", stage, note)


RestartablePipeline = Callable[[OrderRun], Awaitable[None]]


class OrderRunner:
    def __init__(self, store: Store, pipeline: RestartablePipeline, caps: Caps = Caps()):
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
        self.store.close_interrupted()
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
            for attempt in range(NETWORK_TRIES):
                try:
                    await self.pipeline(run)
                    run.at("live", "done")
                    return
                except Exception as e:
                    message = without_secrets("; ".join(causes(e)), order)
                    if attempt + 1 < NETWORK_TRIES and only_the_network(e):
                        log.warning("order %s: the network failed (%s), trying again from where it stopped", order.order_id, message[:200])
                        await asyncio.sleep(min(NETWORK_MOST_WAIT_S, NETWORK_WAIT_S * (attempt + 1)))
                        continue
                    log.error("order %s failed: %s", order.order_id, message)
                    run.at("failed", self.store.order(order.run_id, order.order_id).stage, message[:500])
                    return


NETWORK_TRIES = 10  # About 15 minutes in all: on 19 December Sim Hours' world answered 504 for longer than 4 tries (F38)
NETWORK_WAIT_S = 10.0
NETWORK_MOST_WAIT_S = 60.0
NETWORK_ERRORS = frozenset({"ReadTimeout", "WriteTimeout", "ConnectTimeout", "PoolTimeout", "ConnectError", "ReadError", "WriteError",
                            "RemoteProtocolError", "TimeoutError", "ClosedResourceError"})


def only_the_network(e: BaseException) -> bool:
    """A service that did not answer in time is tried again: what was paid for is kept, so the order goes on from the stage that stopped (F38)."""
    if isinstance(e, BaseExceptionGroup):
        return all(only_the_network(inner) for inner in e.exceptions)
    return type(e).__name__ in NETWORK_ERRORS


def causes(e: BaseException) -> list[str]:
    """The MCP client wraps its errors in groups, whose own message says only that something failed."""
    if isinstance(e, BaseExceptionGroup):
        return list(dict.fromkeys(c for inner in e.exceptions for c in causes(inner)))
    return [f"{type(e).__name__}: {e}"]


def without_secrets(text: str, order: Order) -> str:
    for secret in filter(None, secrets_of(order)):
        text = text.replace(secret, "[hidden]")
    return text
