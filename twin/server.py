import asyncio
import functools
import re
import time
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.responses import Response

from .desk import Desk, Refused
from .scenario import Scenario

QUESTIONS_PER_ORDER = 60
QUESTION_CHARACTERS = 500
RELEASE_FIELDS = {"product_id": ".+", "version": ".+", "repo_url": "https://.+", "commit_sha": "[0-9a-f]{7,64}",
                  "image_digest": "sha256:[0-9a-f]{64}", "webhook_url": "https://.+", "notes": ".{0,1800}"}


def in_an_envelope(tool):
    @functools.wraps(tool)
    async def enveloped(**args) -> dict[str, Any]:
        try:
            return {"ok": True, "data": await tool(**args), "error": None}
        except ToolError as e:
            return {"ok": False, "data": None, "error": {"message": str(e)}}

    return enveloped


def of_a_service(tool, desk: Desk):
    """The service has done its work before its answer sets off, so an event about it can overtake the answer."""
    @functools.wraps(tool)
    async def answered(**args) -> dict[str, Any]:
        try:
            status, response = "ok", await tool(**args)
        except Refused as e:
            status, response = "unavailable" if "status" in e.answer else "error", e.answer
        if desk.answer_after:
            await desk.answer_after()
        return {"tool": tool.__name__, "status": status, "response": response}

    return answered


@dataclass(frozen=True)
class Asked:
    order_id: str
    persona_id: str
    question: str
    answer: str


class World:
    def __init__(self, scenario: Scenario, live: Desk, practice: Desk, factory_token: str, app_token: str):
        self.scenario = scenario
        self.live = live
        self.practice = practice
        self.now: datetime = scenario.starts_at
        self.order_id = ""
        self.asked: list[Asked] = []
        self.release: dict[str, Any] | None = None
        self.change_release: dict[str, Any] | None = None
        self.built = asyncio.Event()
        self.change_reported_at: float | None = None
        self.live_calls_before_release = 0
        self._apps = {factory_token: self._server(practice, factory=True), app_token: self._server(live, factory=False)}
        self.app = Starlette(lifespan=self._lifespan)
        self.app.mount("/", self._route)

    @asynccontextmanager
    async def _lifespan(self, _):
        async with AsyncExitStack() as stack:
            for app in self._apps.values():
                await stack.enter_async_context(app.router.lifespan_context(app))
            yield

    async def _route(self, scope, receive, send):
        if scope["type"] != "http":
            return
        token = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1").removeprefix("Bearer ")
        app = self._apps.get(token)
        await (app or Response(status_code=401))(scope, receive, send)

    def _server(self, desk: Desk, *, factory: bool) -> Starlette:
        mcp = MCPServer(self.scenario.name)
        own = [self.view, *([self.ask_person, self.mark_build_complete, self.report_change_live, self.practice_reset] if factory else [])]
        for tool in (*map(in_an_envelope, own), *(in_an_envelope(of_a_service(getattr(desk, name), desk)) for name in desk.TOOLS)):
            mcp.tool()(tool)
        return mcp.streamable_http_app(json_response=True, stateless_http=True, transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=False))

    async def view(self) -> dict[str, Any]:
        """The run as it stands: the virtual time, the people you can ask and the actions you can take."""
        return {"virtual_now": self.now.isoformat(), "scenario": self.scenario.name, "client_name": self.scenario.client_name,
                "brief": self.scenario.request_text, "phase": "acceptance" if self.built.is_set() else "order",
                "people": [{"id": p.persona_id, "display_name": p.name, "role": p.role, "suggested_questions": []}
                           for p in self.scenario.people],
                "questions_left": QUESTIONS_PER_ORDER - self._asked_for_this_order(),
                "actions": ["ask_person", "mark_build_complete", "report_change_live", "practice_reset", *self.live.TOOLS]}

    async def ask_person(self, persona_id: str, question: str) -> dict[str, Any]:
        """Ask one of the client's people a question of up to 500 characters."""
        person = next((p for p in self.scenario.people if p.persona_id == persona_id), None)
        if person is None:
            raise ToolError(f"404 nobody called {persona_id}")
        if not question.strip() or len(question) > QUESTION_CHARACTERS:
            raise ToolError(f"400 a question has 1 to {QUESTION_CHARACTERS} characters")
        if self._asked_for_this_order() >= QUESTIONS_PER_ORDER:
            raise ToolError(f"429 all {QUESTIONS_PER_ORDER} questions for this order are used")
        answer = person.answer(question)
        self.asked.append(Asked(self.order_id, persona_id, question, answer))
        return {"persona_id": persona_id, "reply": answer}

    async def mark_build_complete(self, order_id: str, release: dict[str, Any]) -> dict[str, Any]:
        """Say the product is released. This starts the shift."""
        if order_id != f"{self.scenario.name}-build":
            raise ToolError(f"404 no build order {order_id}")
        self._check_release(release)
        is_repeat = self.built.is_set()
        if not is_repeat:
            self.release = release
            self.live_calls_before_release = self.live.calls
            self.built.set()
        return {"order_id": order_id, "product_id": self.release.get("product_id") or order_id, "version": self.release["version"],
                "seq": 1, "repeat": is_repeat}

    async def report_change_live(self, order_id: str, version: str, commit_sha: str = "") -> dict[str, Any]:
        """Say the change is live."""
        if order_id != f"{self.scenario.name}-change" or self.order_id != order_id:
            raise ToolError(f"404 no change order {order_id}")
        if not self.built.is_set():
            raise ToolError("build_not_complete")
        self._check_release({"version": version} | ({"commit_sha": commit_sha} if commit_sha else {}))
        if self.change_release is None:
            self.change_release = {"version": version, "commit_sha": commit_sha}
            self.change_reported_at = time.monotonic()
        return {"order_id": order_id, "version": version, "seq": 2}

    async def practice_reset(self) -> dict[str, Any]:
        """Put the practice copy back as it was."""
        self.practice.reset()
        return {"status": "done"}

    def _asked_for_this_order(self) -> int:
        return sum(a.order_id == self.order_id for a in self.asked)

    @staticmethod
    def _check_release(release: dict[str, Any]) -> None:
        if not release.get("version"):
            raise ToolError("invalid_arguments: the release has no version")
        if unknown := set(release) - set(RELEASE_FIELDS):
            raise ToolError(f"invalid_arguments: additional properties are not allowed: {', '.join(sorted(unknown))}")
        for name, shape in RELEASE_FIELDS.items():
            if name in release and not (isinstance(release[name], str) and re.fullmatch(shape, release[name], re.DOTALL)):
                raise ToolError(f"invalid_arguments: {name} does not match {shape}")
