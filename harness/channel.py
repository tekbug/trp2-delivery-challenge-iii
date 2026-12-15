import asyncio
import json
import time
from typing import Any

import httpx2

from .contract import ANSWERS, Delivered, ProductRequest
from .store import LiveRelease, Store


class ProductError(Exception):
    pass


class Channel:
    def __init__(self, store: Store, *, answer_within_s: float = 45.0, answer_without_version_s: float = 5.0, give_up_after_s: float = 900.0,
                 first_pause_s: float = 0.25, longest_pause_s: float = 10.0):
        self.store = store
        self.answer_within_s = answer_within_s
        self.answer_without_version_s = answer_without_version_s
        self.give_up_after_s = give_up_after_s
        self.first_pause_s = first_pause_s
        self.longest_pause_s = longest_pause_s
        self._http = httpx2.AsyncClient(timeout=httpx2.Timeout(give_up_after_s, connect=5.0))
        self._working: dict[tuple[str, str], asyncio.Task[None]] = {}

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
            is_live = self.store.live_release(product_id) is not None
            await asyncio.wait({self._work(product_id, request_id)},
                               timeout=self.answer_within_s if is_live else min(self.answer_within_s, self.answer_without_version_s))
        return self.store.answer_once(product_id, request_id, self._answer(product_id, request_id))

    def accept(self, product_id: str, request_id: str, kind: str, virtual_now: str, payload: dict[str, Any]) -> None:
        self.store.add_delivery(product_id, request_id, kind, virtual_now, payload)
        if not self.store.delivery(product_id, request_id)["final_outcome"]:
            self._work(product_id, request_id)

    def resume(self) -> None:
        for product_id, request_id in self.store.unfinished_deliveries():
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
        live = self.store.live_release(product_id)
        return Delivered(request_id=request_id, status="deferred", served_by_version=live.version if live else "",
                         summary="Accepted and still in progress.")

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
        give_up_at = time.monotonic() + self.give_up_after_s
        pause = self.first_pause_s
        while True:
            error = "no version is live"
            if live := self.store.live_release(product_id):
                try:
                    outcome = await self._ask(live, body)
                    self.store.note_attempt(product_id, request_id, None)
                    self.store.finish_delivery(product_id, request_id, outcome)
                    return
                except ProductError as e:
                    error = f"{live.version}: {e}"
            self.store.note_attempt(product_id, request_id, error)
            if time.monotonic() + pause > give_up_at:
                return
            await asyncio.sleep(pause)
            pause = min(pause * 2, self.longest_pause_s)

    async def _ask(self, live: LiveRelease, body: ProductRequest) -> Delivered:
        try:
            response = await self._http.post(f"{live.url}/deliver", json=body)
            reply = response.json() if response.status_code == 200 else None
        except (httpx2.HTTPError, ValueError) as e:
            raise ProductError(type(e).__name__) from e
        if not isinstance(reply, dict) or reply.get("status") not in ANSWERS:
            raise ProductError(f"HTTP {response.status_code} without a valid status")
        return Delivered(request_id=body["request_id"], status=reply["status"], served_by_version=live.version,
                         summary=str(reply.get("summary", "")))
