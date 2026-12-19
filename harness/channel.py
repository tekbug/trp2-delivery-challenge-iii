import asyncio
import json
import time
from typing import Any

import httpx2

from .contract import ANSWERS, Delivered, ProductRequest
from .store import LiveRelease, Store


NO_VERSION = "no version is live"
WAITS_FOR_THE_CHANGE = "it waits for the client's new rules to go live"
GOES_TO_A_PERSON = "the client's new rules could not be built, so it goes to a person"


class ProductError(Exception):
    pass


class TokenExpired(ProductError):
    """The run ended and the world rejected its token (HTTP 410): stop all retries for this product immediately."""
    pass


class Channel:
    def __init__(self, store: Store, *, answer_within_s: float = 20.0, answer_without_version_s: float = 5.0, give_up_after_s: float = 900.0,
                 first_pause_s: float = 0.5, longest_pause_s: float = 15.0, max_concurrent: int = 4):
        self.store = store
        self.answer_within_s = answer_within_s
        self.answer_without_version_s = answer_without_version_s
        self.give_up_after_s = give_up_after_s
        self.first_pause_s = first_pause_s
        self.longest_pause_s = longest_pause_s
        self._http = httpx2.AsyncClient(timeout=httpx2.Timeout(give_up_after_s, connect=5.0))
        self._working: dict[tuple[str, str], asyncio.Task[None]] = {}
        self._expired_products: set[str] = set()
        self._slots = asyncio.Semaphore(max(1, max_concurrent))

    async def deliver(self, product_id: str, request_id: str, kind: str, virtual_now: str,
                      payload: dict[str, Any]) -> Delivered:
        if not self.store.has_product(product_id):
            return Delivered(request_id=request_id, status="rejected", served_by_version="",
                             summary=f"No product {product_id!r} was ordered here.")
        self.store.add_delivery(product_id, request_id, kind, virtual_now, payload)
        row = self.store.delivery(product_id, request_id)
        if row["first_answer"]:
            return json.loads(row["first_answer"])
        if not row["final_outcome"]:
            is_live = await self._release_for(product_id, row) is not None or self._gives_up_on(product_id, row) is not None
            await asyncio.wait({self._work(product_id, request_id)},
                               timeout=self.answer_within_s if is_live else min(self.answer_within_s, self.answer_without_version_s))
        return self.store.answer_once(product_id, request_id, self._answer(product_id, request_id))

    def accept(self, product_id: str, request_id: str, kind: str, virtual_now: str, payload: dict[str, Any]) -> None:
        self.store.add_delivery(product_id, request_id, kind, virtual_now, payload)
        if not self.store.delivery(product_id, request_id)["final_outcome"]:
            self._work(product_id, request_id)

    def resume(self) -> None:
        """Only resume unfinished deliveries for the newest product so old finished runs never hammer expired tokens."""
        newest = self.store.product_of_run(None)
        if not newest:
            return
        for product_id, request_id in self.store.unfinished_deliveries():
            if product_id == newest:
                self._work(product_id, request_id)

    async def close(self) -> None:
        tasks = list(self._working.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await self._http.aclose()

    def _answer(self, product_id: str, request_id: str) -> Delivered:
        row = self.store.delivery(product_id, request_id)
        if row["final_outcome"]:
            return json.loads(row["final_outcome"])
        live = self.store.release_for(product_id, row["virtual_now"])
        return Delivered(request_id=request_id, status="deferred", served_by_version=live.version if live else "",
                         summary="Accepted and still in progress." if live else f"Accepted, and {self._waits_for(product_id)}.")

    def _waits_for(self, product_id: str) -> str:
        return WAITS_FOR_THE_CHANGE if self.store.live_release(product_id) else NO_VERSION

    async def _release_for(self, product_id: str, row: Any) -> LiveRelease | None:
        """What a version began, that version finishes, under the rules it began with. New work goes by the rules of its time."""
        by_time, live = self.store.release_for(product_id, row["virtual_now"]), self.store.live_release(product_id)
        if live is None or len(self.store.orders_of(product_id)) == 1:
            return by_time
        try:
            response = await self._http.post(f"{live.url}/begun-by", json={"kind": row["kind"], "payload": json.loads(row["payload"])}, timeout=5.0)
            version = response.json()["version"] if response.status_code == 200 else None
        except (httpx2.HTTPError, ValueError, KeyError):
            return None
        return next((r for r in reversed(self.store.releases(product_id)) if r.version == version), by_time)

    def _gives_up_on(self, product_id: str, row: Any) -> LiveRelease | None:
        """The version that can hand this item to a person, once its rules will not come any more. Nobody decides it by the old ones."""
        return self.store.live_release(product_id) if self.store.rules_never_came(product_id, row["virtual_now"]) else None

    def _work(self, product_id: str, request_id: str) -> asyncio.Task[None]:
        key = (product_id, request_id)
        if key not in self._working:
            task = asyncio.create_task(self._finish(product_id, request_id))
            task.add_done_callback(lambda _: self._working.pop(key, None))
            self._working[key] = task
        return self._working[key]

    async def _finish(self, product_id: str, request_id: str) -> None:
        row = self.store.delivery(product_id, request_id)
        body: ProductRequest = {"request_id": request_id, "kind": row["kind"], "virtual_now": row["virtual_now"],
                "payload": json.loads(row["payload"])}
        waited_for, to_a_person = "", False
        while (live := await self._release_for(product_id, row)) is None:
            if live := self._gives_up_on(product_id, row):
                to_a_person = True
                self.store.note_waiting(product_id, request_id, GOES_TO_A_PERSON)
                break
            if waited_for != (waited_for := self._waits_for(product_id)):
                self.store.note_waiting(product_id, request_id, waited_for)
            await asyncio.sleep(min(self.longest_pause_s, 1.0))
        give_up_at = time.monotonic() + self.give_up_after_s
        pause = self.first_pause_s
        while True:
            if product_id in self._expired_products:
                return
            live = live if to_a_person else await self._release_for(product_id, row) or live
            try:
                async with self._slots:
                    outcome = await self._ask(live, body, "hand-over" if to_a_person else "deliver")
                self.store.note_attempt(product_id, request_id, None)
                self.store.finish_delivery(product_id, request_id, outcome)
                return
            except TokenExpired:
                self._expired_products.add(product_id)
                self.store.finish_delivery(
                    product_id, request_id,
                    Delivered(request_id=request_id, status="rejected", served_by_version=live.version,
                              summary="Run ended (world token expired)."),
                )
                for (pid, rid), task in list(self._working.items()):
                    if pid == product_id and rid != request_id:
                        task.cancel()
                return
            except ProductError as e:
                self.store.note_attempt(product_id, request_id, f"{live.version}: {e}")
            if time.monotonic() + pause > give_up_at:
                return
            await asyncio.sleep(pause)
            pause = min(pause * 2, self.longest_pause_s)

    async def _ask(self, live: LiveRelease, body: ProductRequest, where: str) -> Delivered:
        try:
            response = await self._http.post(f"{live.url}/{where}", json=body)
            if response.status_code == 410:
                raise TokenExpired("world token expired")
            reply = response.json() if response.status_code == 200 else None
        except TokenExpired:
            raise
        except (httpx2.HTTPError, ValueError) as e:
            raise ProductError(type(e).__name__) from e
        if not isinstance(reply, dict) or reply.get("status") not in ANSWERS:
            raise ProductError(f"HTTP {response.status_code} without a valid status")
        return Delivered(request_id=body["request_id"], status=reply["status"], served_by_version=live.version,
                         summary=str(reply.get("summary", "")))
