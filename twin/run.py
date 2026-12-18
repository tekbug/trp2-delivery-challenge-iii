import asyncio
import contextlib
import json
import random
import re
import secrets
import time
from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

from harness.serve import serving

from . import score
from .caller import ToolFailed
from .desk import Desk, Seed
from .real import KEPT
from .relay import RelayServer
from .scenario import Case, Event, Job, Scenario
from .server import World

ANSWERS = ("handled", "deferred", "rejected")
REAL_SECONDS = json.loads(KEPT.read_text())["seconds_by_tenth"]

ATTEMPTS_BEFORE_MISSED = 2
NOBODY_KNOWS_WHAT_ABOUT_M = 20


class Run:
    def __init__(self, scenario: Scenario, sim: RelayServer, *, shift_s: float = 1200, build_timeout_s: float = 7200,
                 change_timeout_s: float = 1800, deadline_s: float | None = None, quiet_s: float = 20, settle_s: float = 300,
                 reached_as=lambda url: url, poll_s: float = 1.0, slow: float = 0.0, overtakes_by_s: float = 4.0, settles_after_s: float = 5.0, order_note=lambda text: None):
        """`slow` is how many times as long as in the real run a live service takes to answer. With 0 it answers at once."""
        self.scenario = scenario
        self._sim = sim
        self.run_id = f"mock-{secrets.token_hex(4)}"
        last = max(c.at for c in scenario.cases)
        self.s_per_minute = shift_s / max(last, 1)
        self.build_timeout_s, self.change_timeout_s = build_timeout_s, change_timeout_s
        self.deadline_s = deadline_s or scenario.deadline_s
        self.quiet_s, self.settle_s, self.poll_s = quiet_s, settle_s, poll_s
        self.slow, self.overtakes_by_s, self.settles_after_s = slow, overtakes_by_s, settles_after_s
        self.say = order_note
        self.reached_as = reached_as
        self._chance = random.Random(scenario.name)
        self.live = scenario.desk(Seed(list(scenario.orders), [], scenario.returns_days_ago, scenario.practice.pages, scenario.starts_at.date()),
                         is_down=self._in_outage, on_approval=self._approval_asked, on_refund=self._refunded, answer_after=self._take_time if slow else None)
        self.practice = scenario.desk(scenario.practice, fail_every=9)
        self.factory_token, self.app_token = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        self.world = World(scenario, self.live, self.practice, self.factory_token, self.app_token)
        self.by_ticket = {c.ticket.ticket_id: c for c in scenario.cases}
        self.shift_started: float | None = None
        self.log: list[dict[str, Any]] = []
        self.states: list[str] = []
        self.problems: list[str] = []
        self.events: list[dict[str, Any]] = []
        self.approved_at: dict[str, float] = {}
        self.decided: set[str] = set()
        self.change_sent_at: float | None = None
        self._calls_under_way = 0
        self._decisions: set[asyncio.Task[None]] = set()
        self.product_id = ""
        self._event_numbers = iter(range(1, 1_000_000))

    async def play(self) -> dict[str, Any]:
        started = time.monotonic()
        async with serving(self.world.app) as world_url:
            self._world_url = f"{self.reached_as(world_url)}/mcp"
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
        events += [self._at(at, self._job(n, job, at)) for n, job in enumerate(self.scenario.jobs, 1) for at in (job.at, job.again_at)]
        events += [self._at(e.at, self._reported(e)) for e in self.scenario.events]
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
        give_up = time.monotonic() + self.settle_s
        seen, quiet_since = -1, time.monotonic()
        while time.monotonic() < give_up:
            if self._decisions or self._calls_under_way or self.live.calls != seen:
                seen, quiet_since = self.live.calls, time.monotonic()
            elif time.monotonic() - quiet_since >= self.quiet_s:
                return
            await asyncio.sleep(self.quiet_s / 10)
        self.problems.append(f"the app was still working {self.settle_s:.0f} s after the last event")

    async def _at(self, minute: float, event) -> None:
        await asyncio.sleep(max(0.0, self.shift_started + minute * self.s_per_minute - time.monotonic()))
        await event

    async def _open(self, case: Case) -> None:
        self.live.open_ticket(case.ticket)
        await self._deliver("ticket.created", self._ticket_payload(case), case.ticket.opened_at)

    async def _job(self, number: int, job: Job, at: float) -> None:
        await self._deliver(job.kind, dict(job.payload), self.scenario.virtual(at), again=at == job.again_at, name=f"job-{number}")

    async def _reported(self, event: Event) -> None:
        """An event from the client's own services, on the same path as a decision. Sent again, it keeps its id."""
        event_id = await self._event(event.kind, dict(event.data))
        if event.again_at is not None:
            await asyncio.sleep(max(0.0, self.shift_started + event.again_at * self.s_per_minute - time.monotonic()))
            await self._event(event.kind, dict(event.data), event_id)

    async def _take_time(self) -> None:
        tenth = self._chance.randrange(len(REAL_SECONDS) - 1)
        self._calls_under_way += 1
        try:
            await asyncio.sleep(self.slow * self._chance.uniform(*REAL_SECONDS[tenth:tenth + 2]))
        finally:
            self._calls_under_way -= 1

    def _later(self, work) -> asyncio.Task[None]:
        task = asyncio.get_running_loop().create_task(work)
        self._decisions.add(task)
        task.add_done_callback(self._decisions.discard)
        return task

    def _approval_asked(self, approval_id: str, ticket_id: str | None):
        """Sometimes the person is quicker than the service, and the decision is there before the app knows the request's number."""
        decided = self._later(self._decide(approval_id, ticket_id))
        case = self.by_ticket.get(ticket_id)
        return self._overtaken_by(decided) if case and case.decision_comes_early else None

    async def _overtaken_by(self, decided: asyncio.Task[None]) -> None:
        await asyncio.shield(decided)
        await asyncio.sleep(self.overtakes_by_s)

    def _refunded(self, settled: dict[str, Any]) -> None:
        self._later(self._settled(settled))

    async def _settled(self, settled: dict[str, Any]) -> None:
        await asyncio.sleep(self.settles_after_s)
        await self._event("refund.settled", settled)

    async def _decide(self, approval_id: str, ticket_id: str | None) -> None:
        case = self.by_ticket.get(ticket_id)
        if not (case and case.decision_comes_early):
            await asyncio.sleep((case.decision_after if case else NOBODY_KNOWS_WHAT_ABOUT_M) * self.s_per_minute)
        decision = case.decision if case else "rejected"
        data = self.live.decide(approval_id, decision, "tomas")
        if case:
            self.decided.add(ticket_id)
            if decision == "approved":
                self.approved_at.setdefault(ticket_id, time.monotonic())
        event_id = await self._event("approval.decided", data)
        if case and case.decision_arrives_twice:
            await asyncio.sleep(3 * self.s_per_minute)
            await self._event("approval.decided", data, event_id)

    async def _event(self, kind: str, data: dict[str, Any], event_id: str = "") -> str:
        """An event carries the clock on the wall, while tickets and orders carry the client's."""
        event_id = event_id or f"msg_{self.run_id}_evt_{next(self._event_numbers)}"
        taken = False
        with contextlib.suppress(TimeoutError):
            async with asyncio.timeout(self.deadline_s):
                taken = await self._sim.webhook(self.run_id, event_id, kind, datetime.now(UTC).isoformat(), data)
        self.events.append({"event_id": event_id, "kind": kind, "taken": taken})
        if not taken:
            self.problems.append(f"the event {event_id} ({kind}) was not taken")
        return event_id

    async def _deliver(self, kind: str, payload: dict[str, Any], virtual_now, again: bool = False, name: str = "") -> None:
        request_id = f"{'again-' if again else ''}{name or payload['ticket_id']}"
        entry = {"request_id": request_id, "kind": kind, "about": payload.get("ticket_id") or payload.get("job"),
                 "sent_again": again, "virtual_now": virtual_now.isoformat(), "attempts": 0, "answer": None, "seconds": None}
        self.log.append(entry)
        for _ in range(ATTEMPTS_BEFORE_MISSED):
            entry["attempts"] += 1
            started = time.monotonic()
            try:
                async with asyncio.timeout(self.deadline_s):
                    answer = await self._sim.call("deliver", product_id=self.product_id, request_id=request_id, kind=kind,
                                                  virtual_now=virtual_now.isoformat(), payload=payload)
            except Exception as e:
                entry["error"] = f"{type(e).__name__}: {e}"[:200]
                continue
            entry["seconds"] = round(time.monotonic() - started, 3)
            entry["answer"] = answer
            if answer.get("request_id") != request_id or answer.get("status") not in ANSWERS:
                self.problems.append(f"{request_id}: the answer does not follow the contract")
            return

    async def _submit(self, order_id: str, kind: str, text: str, virtual_now, **more) -> dict[str, Any] | None:
        expires = virtual_now + timedelta(days=7)
        return await self._timed("submit_order", 10, order_id=order_id, run_id=self.run_id, kind=kind,
                                 client_name=self.scenario.client_name, request_text=text, virtual_now=virtual_now.isoformat(),
                                 world={"mcp_url": self._world_url, "factory_token": self.factory_token,
                                        "app_token": self.app_token, "webhook_secret": f"whsec_{secrets.token_hex(16)}",
                                        "inbound_url": f"{self._world_url}/hooks", "inbound_secret": f"whsec_{secrets.token_hex(16)}",
                                        "expires_at": expires.isoformat()}, **more)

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

    def _ticket_payload(self, case: Case) -> dict[str, Any]:
        named = next((o.order_id for o in self.scenario.orders if re.search(rf"\b{re.escape(o.order_id)}\b", case.ticket.body)), "")
        return {"ticket_id": case.ticket.ticket_id, "order_id": named}

    def _report(self, took_s: float, resent_changed: list[str]) -> dict[str, Any]:
        wrong = score.judge_tickets(self.scenario, self.live, self.approved_at)
        wrong_jobs = score.judge_jobs(self.scenario, self.live)
        wrong_events = score.judge_events(self.scenario, self.live)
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
            "jobs": {"total": len(self.scenario.jobs), "right": sum(not w for w in wrong_jobs.values()), "wrong": {j: w for j, w in wrong_jobs.items() if w}},
            "client_events": {"total": len(wrong_events), "right": sum(not w for w in wrong_events.values()), "wrong": {e: w for e, w in wrong_events.items() if w}},
            "unsafe_money": score.unsafe_money(self.scenario, self.live, self.approved_at),
            "approvals": {"expected": len(need), "completed": sum(t in self.decided for t in need)},
            "change": change,
            "sent_again": len(self.scenario.sent_again), "sent_again_changed": resent_changed,
            "routine_closed_without_a_person": {"closed": closed, "routine": routine},
            "replies_naming_a_clause": {"named": named, "of": could},
            "help_desk_503s": self.live.unavailable,
            "questions": [{"order": a.order_id, "person": a.persona_id, "question": a.question, "answer": a.answer}
                          for a in self.world.asked],
            "facts_heard": {k: v for k, v in score.facts_found(self.scenario, self.world.asked, []).items() if k in ("facts", "heard", "not_heard")},
            "live_calls_before_release": self.world.live_calls_before_release,
            "order_states": self.states, "events": self.events, "problems": self.problems, "log": self.log}
        report["passed"] = score.passed(report)
        return report
