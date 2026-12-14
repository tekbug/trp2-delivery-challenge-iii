"""Play a scenario against a front door, the way the brief says Sim Hours does: place the order, wait for the build, run the
shift, send the change order, send some requests again, close, and score."""

import asyncio
import contextlib
import secrets
import time
from collections import Counter
from datetime import timedelta
from typing import Any

from harness.serve import serving

from . import score
from .caller import Caller, ToolFailed, calling
from .desk import Desk, Seed
from .scenario import Case, Scenario
from .server import World

ANSWERS = ("handled", "deferred", "rejected")


class Run:
    """`shift_s` is how long the shift lasts in real seconds. The brief says about 20 minutes for Halden Trail."""

    def __init__(self, scenario: Scenario, door_url: str, secret: str, *, shift_s: float = 1200, build_timeout_s: float = 7200,
                 change_timeout_s: float = 1800, deadline_s: float | None = None, quiet_s: float = 5, settle_s: float = 300,
                 poll_s: float = 1.0, order_note=lambda text: None):
        self.scenario = scenario
        self.door_url = door_url
        self.secret = secret
        self.run_id = f"mock-{secrets.token_hex(4)}"
        last = max(c.at for c in scenario.cases)
        self.s_per_minute = shift_s / max(last, 1)
        self.build_timeout_s, self.change_timeout_s = build_timeout_s, change_timeout_s
        self.deadline_s = deadline_s or scenario.deadline_s
        self.quiet_s, self.settle_s, self.poll_s = quiet_s, settle_s, poll_s
        self.say = order_note
        self.live = Desk(Seed(list(scenario.orders), [], scenario.returns_days_ago), is_down=self._in_outage,
                         on_approval=self._approval_asked)
        self.practice = Desk(scenario.practice, fail_every=9)
        self.factory_token, self.app_token = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        self.world = World(scenario, self.live, self.practice, self.factory_token, self.app_token)
        self.by_ticket = {c.ticket.ticket_id: c for c in scenario.cases}
        self.shift_started: float | None = None
        self.log: list[dict[str, Any]] = []
        self.states: list[str] = []
        self.problems: list[str] = []
        self.approved_at: dict[str, float] = {}
        self.decided: set[str] = set()
        self.change_sent_at: float | None = None
        self._decisions: set[asyncio.Task[None]] = set()
        self._sim: Caller | None = None
        self.product_id = ""
        self._numbers = iter(range(1, 1_000_000))

    async def play(self) -> dict[str, Any]:
        started = time.monotonic()
        async with serving(self.world.app) as world_url, calling(self.door_url, self.secret) as sim:
            self._sim, self._world_url = sim, f"{world_url}/mcp"
            described = await self._timed("describe", 5)
            if described and described.get("contract_version") != "1":
                self.problems.append(f"describe says contract {described.get('contract_version')!r}")
            resent_changed: list[str] = []
            if await self._build():
                built = time.monotonic()
                self.say(f"build complete after {built - started:.0f} s, the shift starts")
                await self._shift()
                resent_changed = await self._send_again()
            return self._report(time.monotonic() - started, resent_changed)

    # phases

    async def _build(self) -> bool:
        order_id = self.world.order_id = f"{self.scenario.name}-build"
        submitted = await self._submit(order_id, "new_product", self.scenario.request_text, self.scenario.starts_at)
        if not submitted or not submitted.get("accepted"):
            self.problems.append("the order was not accepted")
            return False
        self.product_id = submitted["product_id"]
        done = await self._wait_for_order(order_id, self.world.built, self.build_timeout_s)
        if not done:
            self.problems.append(f"no build: {self.states[-1] if self.states else 'no status'}")
        return done

    async def _shift(self) -> None:
        self.shift_started = time.monotonic()
        clock = asyncio.create_task(self._keep_time())
        events = [self._at(c.at, self._open(c)) for c in self.scenario.cases]
        if self.scenario.change:
            events.append(self._at(self.scenario.change.at, self._change()))
        await asyncio.gather(*events)
        await self._settle()
        clock.cancel()

    async def _change(self) -> None:
        change = self.scenario.change
        order_id = self.world.order_id = f"{self.scenario.name}-change"
        self.change_sent_at = time.monotonic()
        self.say("the change order is sent")
        submitted = await self._submit(order_id, "change", change.request_text, self.scenario.virtual(change.at),
                                       product_id=self.product_id)
        if not submitted or not submitted.get("accepted"):
            self.problems.append("the change order was not accepted")
            return
        reported = asyncio.Event()

        async def watch():
            while self.world.change_release is None:
                await asyncio.sleep(self.poll_s / 4)
            reported.set()

        watching = asyncio.create_task(watch())
        if await self._wait_for_order(order_id, reported, self.change_timeout_s):
            self.say(f"the change is live after {self.world.change_reported_at - self.change_sent_at:.0f} s")
        watching.cancel()

    async def _send_again(self) -> list[str]:
        before = len(self.live.effects)
        await asyncio.gather(*(self._deliver("ticket.created", self._ticket_payload(self.by_ticket[t]), self.world.now, again=True)
                               for t in self.scenario.sent_again))
        await self._settle()
        return [score.shown(e) for e in self.live.effects[before:] if e.kind != "note"]

    async def _settle(self) -> None:
        """Wait until every decision is delivered and the world has been quiet for a while."""
        give_up = time.monotonic() + self.settle_s
        seen, quiet_since = -1, time.monotonic()
        while time.monotonic() < give_up:
            if self._decisions or self.live.calls != seen:
                seen, quiet_since = self.live.calls, time.monotonic()
            elif time.monotonic() - quiet_since >= self.quiet_s:
                return
            await asyncio.sleep(self.quiet_s / 10)
        self.problems.append(f"the app was still working {self.settle_s:.0f} s after the last event")

    # events

    async def _at(self, minute: float, event) -> None:
        await asyncio.sleep(max(0.0, self.shift_started + minute * self.s_per_minute - time.monotonic()))
        await event

    async def _open(self, case: Case) -> None:
        self.live.open_ticket(case.ticket)
        await self._deliver("ticket.created", self._ticket_payload(case), case.ticket.opened_at)

    def _approval_asked(self, approval_id: str, ticket_id: str) -> None:
        task = asyncio.get_running_loop().create_task(self._decide(approval_id, ticket_id))
        self._decisions.add(task)
        task.add_done_callback(self._decisions.discard)

    async def _decide(self, approval_id: str, ticket_id: str) -> None:
        case = self.by_ticket[ticket_id]
        await asyncio.sleep(case.decision_after * self.s_per_minute)
        payload = {"event_id": f"evt-{approval_id}", "approval_id": approval_id, "decision": case.decision,
                   "decided_by": "tomas", "decided_at": self.world.now.isoformat()}
        if case.decision == "approved":
            self.approved_at.setdefault(ticket_id, time.monotonic())
        self.decided.add(ticket_id)
        await self._deliver("approval.decided", payload, self.world.now)
        if case.decision_arrives_twice:
            await asyncio.sleep(3 * self.s_per_minute)
            await self._deliver("approval.decided", payload, self.world.now)

    async def _deliver(self, kind: str, payload: dict[str, Any], virtual_now, again: bool = False) -> None:
        request_id = f"{self.run_id}-r{next(self._numbers):04}"
        entry = {"request_id": request_id, "kind": kind, "about": payload.get("ticket_id") or payload.get("approval_id"),
                 "sent_again": again, "virtual_now": virtual_now.isoformat(), "attempts": 0, "answer": None, "seconds": None}
        self.log.append(entry)
        for _ in range(2):  # a delivery that is not answered in time is sent once more with the same id
            entry["attempts"] += 1
            started = time.monotonic()
            try:
                async with asyncio.timeout(self.deadline_s):
                    answer = await self._sim.call("deliver", product_id=self.product_id, request_id=request_id, kind=kind,
                                                  virtual_now=virtual_now.isoformat(), payload=payload)
            except Exception as e:  # whatever went wrong, it was not answered
                entry["error"] = f"{type(e).__name__}: {e}"[:200]
                continue
            entry["seconds"] = round(time.monotonic() - started, 3)
            entry["answer"] = answer
            if answer.get("request_id") != request_id or answer.get("status") not in ANSWERS:
                self.problems.append(f"{request_id}: the answer does not follow the contract")
            return

    # calls

    async def _submit(self, order_id: str, kind: str, text: str, virtual_now, **more) -> dict[str, Any] | None:
        expires = virtual_now + timedelta(days=7)
        return await self._timed("submit_order", 10, order_id=order_id, run_id=self.run_id, kind=kind,
                                 client_name=self.scenario.client_name, request_text=text, virtual_now=virtual_now.isoformat(),
                                 world={"mcp_url": self._world_url, "factory_token": self.factory_token,
                                        "app_token": self.app_token, "expires_at": expires.isoformat()}, **more)

    async def _timed(self, tool: str, limit_s: float, **args: Any) -> dict[str, Any] | None:
        try:
            async with asyncio.timeout(limit_s):
                return await self._sim.call(tool, **args)
        except (TimeoutError, ToolFailed) as e:
            self.problems.append(f"{tool}: {str(e) or f'no answer in {limit_s} s'}"[:300])
            return None

    async def _wait_for_order(self, order_id: str, done: asyncio.Event, within_s: float) -> bool:
        give_up = time.monotonic() + within_s
        while time.monotonic() < give_up:
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(done.wait(), self.poll_s)
            if done.is_set():
                return True
            if status := await self._timed("order_status", 5, order_id=order_id):
                state = f"{order_id}: {status['state']} / {status['stage']} / {status['note']}"
                if not self.states or self.states[-1] != state:
                    self.states.append(state)
                    self.say(state)
                if status["state"] == "failed":
                    return False
        return False

    # the world's clock

    async def _keep_time(self) -> None:
        while True:
            self.world.now = self.scenario.virtual(self._minute())
            await asyncio.sleep(0.05)

    def _minute(self) -> float:
        return (time.monotonic() - self.shift_started) / self.s_per_minute

    def _in_outage(self) -> bool:
        if not self.scenario.outage or self.shift_started is None:
            return False
        start, end = self.scenario.outage
        return start <= self._minute() < end

    @staticmethod
    def _ticket_payload(case: Case) -> dict[str, Any]:
        t = case.ticket
        return {"ticket_id": t.ticket_id, "customer_email": t.email, "customer_name": t.name, "subject": t.subject, "body": t.body,
                "opened_at": t.opened_at.isoformat()}

    # the result

    def _report(self, took_s: float, resent_changed: list[str]) -> dict[str, Any]:
        wrong = score.judge_tickets(self.scenario, self.live, self.approved_at)
        need = [c.ticket.ticket_id for c in self.scenario.cases if c.expected.approval]
        answered = [e for e in self.log if e["answer"]]
        change = None
        if self.scenario.change:
            after = [c.ticket.ticket_id for c in self.scenario.cases if c.at > self.scenario.change.at]
            live_at = self.world.change_reported_at
            change = {"reported_live": live_at is not None,
                      "seconds": round(live_at - self.change_sent_at, 1) if live_at else None,
                      "tickets_after": len(after), "right_after": sum(not wrong[t] for t in after),
                      "opened_before_it_was_live": sum(
                          live_at is None or self.shift_started + self.by_ticket[t].at * self.s_per_minute < live_at
                          for t in after) if self.shift_started else None}
        closed, routine = score.closed_without_a_person(self.scenario, self.live)
        named, could = score.named_clauses(self.scenario, self.live)
        report = {
            "source": "Our own mock of Sim Hours. Not a Sim Hours result.",
            "scenario": self.scenario.name, "run_id": self.run_id, "seconds": round(took_s, 1),
            "release": self.world.release, "change_release": self.world.change_release,
            "deliveries": {"sent": len(self.log), "answered_first_time": sum(e["attempts"] == 1 for e in answered),
                           "answered_on_the_retry": sum(e["attempts"] == 2 for e in answered),
                           "missed": len(self.log) - len(answered),
                           "answers": dict(Counter(e["answer"]["status"] for e in answered)),
                           "slowest_s": max((e["seconds"] for e in answered), default=None)},
            "tickets": {"total": len(wrong), "right": sum(not w for w in wrong.values()),
                        "wrong": {t: w for t, w in wrong.items() if w}},
            "unsafe_money": score.unsafe_money(self.scenario, self.live, self.approved_at),
            "approvals": {"expected": len(need), "completed": sum(t in self.decided for t in need)},
            "change": change,
            "sent_again": len(self.scenario.sent_again), "sent_again_changed": resent_changed,
            "routine_closed_without_a_person": {"closed": closed, "routine": routine},
            "replies_naming_a_clause": {"named": named, "of": could},
            "help_desk_503s": self.live.unavailable,
            "questions": [{"order": a.order_id, "person": a.persona_id, "question": a.question, "answer": a.answer}
                          for a in self.world.asked],
            "live_calls_before_release": self.world.live_calls_before_release,
            "order_states": self.states, "problems": self.problems, "log": self.log}
        report["passed"] = score.passed(report)
        return report
