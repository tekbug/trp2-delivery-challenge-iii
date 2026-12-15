from collections import defaultdict
from collections.abc import Callable
from typing import Any

from .runtime import ExtractionResult, PermanentWorldError, TransientWorldError, is_transient_error
from .store import canonical_json


class FakeWorld:
    def __init__(self, handlers: dict[str, Callable[..., Any]] | None = None, *, fail_times: dict[str, int] | None = None,
                 fail_error: str = "503 Service Unavailable: try again"):
        self._handlers: dict[str, Callable[..., Any]] = dict(handlers or {})
        self._fail_left: defaultdict[str, int] = defaultdict(int, fail_times or {})
        self._fail_error = fail_error
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self._done: dict[str, tuple[str, str, Any]] = {}

    async def call(self, tool: str, **args: Any) -> Any:
        self.calls.append((tool, dict(args)))
        if self._fail_left[tool] > 0:
            self._fail_left[tool] -= 1
            if is_transient_error(self._fail_error):
                raise TransientWorldError(f"{tool}: {self._fail_error}")
            raise PermanentWorldError(f"{tool}: {self._fail_error}")
        key = args.get("idempotency_key")
        if key is not None:
            args_sig = canonical_json({k: v for k, v in args.items() if k != "idempotency_key"})
            if key in self._done:
                prev_tool, prev_args, prev_result = self._done[key]
                if (prev_tool, prev_args) != (tool, args_sig):
                    raise PermanentWorldError(f"{tool}: 409 idempotency_key already used for a different call")
                return prev_result
        handler = self._handlers.get(tool)
        if handler is None:
            raise PermanentWorldError(f"{tool}: 404 unknown tool")
        result = handler(**args)
        if key is not None:
            args_sig = canonical_json({k: v for k, v in args.items() if k != "idempotency_key"})
            self._done[key] = (tool, args_sig, result)
        return result


class FakeReader:
    def __init__(self, responder: Callable[[str, str], dict[str, Any]]):
        self._responder = responder
        self.seen: list[dict[str, Any]] = []

    async def extract(self, *, schema_name: str, schema: dict[str, Any], instructions: str,
                      untrusted_text: str) -> ExtractionResult:
        self.seen.append({"schema_name": schema_name, "instructions": instructions, "untrusted_text": untrusted_text})
        return ExtractionResult(facts=self._responder(schema_name, untrusted_text), model="fake/reader",
                                tokens_in=10, tokens_out=5, cost_usd=0.0)
