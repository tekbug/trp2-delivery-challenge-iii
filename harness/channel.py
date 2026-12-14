"""The traffic channel: take a delivery, pass it to the product's live version, answer before the deadline.

A product is a local HTTP service. `POST /deliver` takes {request_id, kind, virtual_now, payload} and returns
{status, summary}. The channel may send it the same request again after a failure, so a product must be safe to repeat.
"""

import asyncio
import json
import time
from typing import Any

import httpx2

from .contract import ANSWERS, Delivered
from .store import LiveRelease, Store


class ProductError(Exception):
    """The live version did not give a usable answer. Trying again may help."""


class Channel:
    def __init__(self, store: Store, *, answer_within_s: float = 45.0, give_up_after_s: float = 900.0,
                 first_pause_s: float = 0.25, longest_pause_s: float = 10.0):
        self.store = store
        self.answer_within_s = answer_within_s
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
        if row["answer"]:
            return json.loads(row["answer"])
        if not row["outcome"]:
            await asyncio.wait({self._work(product_id, request_id)}, timeout=self.answer_within_s)
        return self.store.answer_once(product_id, request_id, self._answer(product_id, request_id))

    def resume(self) -> None:
        """After a restart, finish every delivery that was accepted and not finished."""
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
        if row["outcome"]:
            return json.loads(row["outcome"])
        live = self.store.live_release(product_id)
        return Delivered(request_id=request_id, status="deferred", served_by_version=live.version if live else "",
                         summary="Accepted and still in progress.")

    def _work(self, product_id: str, request_id: str) -> asyncio.Task[None]:
        """One task per delivery, however many callers wait for it. It outlives them all."""
        key = (product_id, request_id)
        if key not in self._working:
            task = asyncio.create_task(self._finish(product_id, request_id))
            task.add_done_callback(lambda _: self._working.pop(key, None))
            self._working[key] = task
        return self._working[key]

    async def _finish(self, product_id: str, request_id: str) -> None:
        row = self.store.delivery(product_id, request_id)
        body = {"request_id": request_id, "kind": row["kind"], "virtual_now": row["virtual_now"],
                "payload": json.loads(row["payload"])}
        give_up_at = time.monotonic() + self.give_up_after_s
        pause = self.first_pause_s
        while True:
            error = "no version is live"
            # Read the live version on every attempt: the switch may have happened since the last one.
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
                return  # stays unfinished in the store, with its last error
            await asyncio.sleep(pause)
            pause = min(pause * 2, self.longest_pause_s)

    async def _ask(self, live: LiveRelease, body: dict[str, Any]) -> Delivered:
        try:
            response = await self._http.post(f"{live.url}/deliver", json=body)
            reply = response.json() if response.status_code == 200 else None
        except (httpx2.HTTPError, ValueError) as e:
            raise ProductError(type(e).__name__) from e
        if not isinstance(reply, dict) or reply.get("status") not in ANSWERS:
            raise ProductError(f"HTTP {response.status_code} without a valid status")
        return Delivered(request_id=body["request_id"], status=reply["status"], served_by_version=live.version,
                         summary=str(reply.get("summary", "")))
