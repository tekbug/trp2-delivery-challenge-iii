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
                 fail_with: int | None = None, fail_after_calls: int = 0):
        self.steps = steps or []
        self.cost = cost
        self.hang = hang
        self.fail_with = fail_with
        self.fail_after_calls = fail_after_calls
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
