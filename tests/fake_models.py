import asyncio
import json
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route

REFUSED_BY_THE_ROUTER = "This change was not made"


class FakeModels:
    def __init__(self, steps: list[tuple[str, dict[str, Any]]] | None = None, *, cost: float = 0.001, hang: bool = False,
                 fail_with: int | None = None, fail_after_calls: int = 0, goes_quiet_in: tuple[int, ...] = ()):
        self.steps = steps or []
        self.cost = cost
        self.hang = hang
        self.fail_with = fail_with
        self.fail_after_calls = fail_after_calls
        self.goes_quiet_in = goes_quiet_in
        self.asked: list[str] = []
        self.released = asyncio.Event()
        self._step = 0
        self.app = Starlette(routes=[Route("/v1/chat/completions", self._complete, methods=["POST"])])

    async def _complete(self, request: Request):
        body = await request.json()
        self.asked.append(body["model"])
        if self.hang:
            await self.released.wait()
        if self.fail_with and len(self.asked) > self.fail_after_calls:
            return JSONResponse({"error": {"message": "invalid request", "code": self.fail_with}}, status_code=self.fail_with)
        if REFUSED_BY_THE_ROUTER in json.dumps(body["messages"][-1]):
            self._step -= 1
        if len(self.asked) in self.goes_quiet_in:
            return StreamingResponse(self._quiet(), media_type="text/event-stream")
        now = self.steps[self._step] if self._step < len(self.steps) else None
        self._step += 1
        delta: dict[str, Any] = {"role": "assistant", "content": "Working on it." if now else "Done."}
        if now:
            delta["tool_calls"] = [{"index": 0, "id": f"t{self._step}", "type": "function",
                                    "function": {"name": now[0], "arguments": json.dumps(now[1])}}]
        prompt = len(json.dumps(body["messages"])) // 4
        usage = {"prompt_tokens": prompt, "completion_tokens": 100, "total_tokens": prompt + 100, "cost": self.cost}

        def chunk(d: dict[str, Any], finish: str | None = None, **more: Any) -> str:
            return "data: " + json.dumps({"id": f"c{self._step}", "object": "chat.completion.chunk", "model": body["model"],
                                          "choices": [{"index": 0, "delta": d, "finish_reason": finish}], **more}) + "\n\n"

        async def stream():
            yield chunk(delta)
            yield chunk({}, "tool_calls" if now else "stop", usage=usage)
            yield "data: [DONE]\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream")


    async def _quiet(self):
        yield "data: " + json.dumps({"id": "q", "object": "chat.completion.chunk", "choices": [{"index": 0, "delta": {"role": "assistant", "content": "Let me"}}]}) + "\n\n"
        while not self.released.is_set():
            yield ": OPENROUTER PROCESSING\n\n"
            await asyncio.sleep(0.2)


class FakeMind:
    def __init__(self, replies: dict[str, list[Any]], *, cost: float | None = 0.001, refuse_first: int = 0, hang_on: str = "", down: tuple[str, ...] = (),
                 cut_off: tuple[str, int] = ("", 0)):
        self.replies = replies
        self.cost = cost
        self.refuse_first = refuse_first
        self.hang_on = hang_on
        self.down = down
        self.cut_off = cut_off
        self.bodies: list[dict[str, Any]] = []
        self.released = asyncio.Event()
        self._given: dict[str, int] = {}
        self.app = Starlette(routes=[Route("/v1/chat/completions", self._complete, methods=["POST"])])

    def _is_down(self, body: dict[str, Any]) -> bool:
        return body["model"] in self.down or any(p in self.down for p in body.get("provider", {}).get("only", []))

    def prompts(self, shape: str) -> list[str]:
        return [b["messages"][-1]["content"] for b in self.bodies if b["response_format"]["json_schema"]["name"] == shape]

    async def _complete(self, request: Request) -> JSONResponse:
        body = await request.json()
        self.bodies.append(body)
        if len(self.bodies) <= self.refuse_first or self._is_down(body):
            return JSONResponse({"error": {"message": "busy", "code": 503}}, status_code=503)
        shape = body["response_format"]["json_schema"]["name"]
        if shape == self.hang_on:
            await self.released.wait()
        turn = self._given.get(shape, 0)
        self._given[shape] = turn + 1
        reply = self.replies[shape][min(turn, len(self.replies[shape]) - 1)]
        text = reply if isinstance(reply, str) else json.dumps(reply)
        usage: dict[str, Any] = {"prompt_tokens": len(json.dumps(body)) // 4, "completion_tokens": len(text) // 4}
        if self.cost is not None:
            usage["cost"] = self.cost
        return JSONResponse({"model": body["model"], "usage": usage,
                             "choices": [{"finish_reason": "length" if shape == self.cut_off[0] and turn < self.cut_off[1] else "stop", "message": {"role": "assistant", "content": text}}]})
