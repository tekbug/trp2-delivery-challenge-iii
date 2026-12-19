import asyncio
import json
import re
from collections import Counter
from collections.abc import Callable, Iterator
from functools import partial
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from .models import EVERY_MODEL, GLM, GLM_FREE, NEON, NEON_NOT_URGENT, FirstThatAnswers, ModelFailed, Offer, OutOfMoney, Purse, Upstream
from .mold import NO_REASON, PAGE, Answered, CaseEnd, Conversation, Corrections, Draft, Mold, Service, Statement, grounded, names_after_the_last, names_never_explained, unknown_refs, unused
from .orders import OrderRun, without_secrets
from .practice import page_text, read_what_needs_no_id
from .world import WorldClient, WorldError, entering

ASKERS = EVERY_MODEL
LIVE_ASKERS = (NEON_NOT_URGENT, NEON, GLM_FREE, GLM)
WRITERS = (NEON_NOT_URGENT, NEON)
QUESTIONS_PER_ORDER = 60
QUESTION_CHARACTERS = 500
KEPT_TO_CONFIRM_DEFAULTS = 12
PEOPLE_ASKED_ABOUT_A_CASE = 3
DOES_NOT_KNOW = re.compile(r"\b(not sure|(do not|don.t) know|no idea|(cannot|can.t) help|ask (a|another) colleague|ask some(one|body))\b", re.IGNORECASE)
KEPT_FOR_NUMBERED_RULES = 8
MOST_REPEATS_SHOWN = 8
FACTORY_ONLY = {"view", "ask_person", "mark_build_complete", "report_change_live", "practice_reset"}
MOST_TOKENS_A_ROUND = 4000
OPENING_QUESTION = "How will you measure the success of this app a month from now, and what would make you call it a failure?"
CLOSING_QUESTION = ("Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in "
                    "their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?")
JOB_QUESTION = ("The app gets a scheduled job called {name} ({kind}). What exactly has to come out of it, for which period? Which records count and which are left out? "
                "And what goes wrong when it is done late, twice or not at all?")

SUBJECTS = {
    "outcomes": "every kind of request the app will meet, what decides between one outcome and another, and who chooses when the rules allow more than one",
    "time": "limits of time: how long, how early or late, counted from when, and what happens beyond them",
    "money": "what is paid, charged, held back, returned, capped or rounded, and who pays for what",
    "already_done": "what happens when part of it was already paid, returned, used or changed before",
    "special_people": "people treated differently: by age, account or history, or because someone else paid or asks for them",
    "special_things": "goods, services, places or times that are treated differently or excluded",
    "parts": "things sold, booked or used together, and what happens to one part of them",
    "not_as_promised": "things that are incomplete, damaged, faulty or not what was asked for",
    "approval": "what needs a person's approval, where it is asked, and how the decision comes back",
    "to_a_person": "what must always go to a person",
    "missing": "what to do when something is missing, does not match or cannot be found",
    "repeats": "the same request or the same event arriving twice",
    "systems": "what goes wrong with the services in the list, and what the app should do then",
    "events": "events and scheduled jobs that are not a customer's message: which ones come, when, and what the app does with them",
    "writing": "how the app writes to people: tone, what every message must contain, how it is signed",
    "practice": "which records the practice copy of the services holds, by their ids, so that the app can be tried on them"}

INTERVIEWER = f"""You find out what a client needs before an app is built for them. The app will act on its own, on live requests, with real \
consequences. Once it is built, nobody can be asked. The client's request leaves things out. Their people know them, but they answer \
only what they are asked, and they will not tell you that you forgot to ask something.

How to ask:
- One subject per question, in plain words, at most 500 characters. Broad questions get vague answers.
- Ask each person what their work would teach them.
- Name the thing you are asking about. "What happens with X?" gets more than "are there other rules?"
- When an answer gives a rule, ask what it leaves open: the exact limit, whether the limit itself is inside it, what it is counted from, \
what happens beyond it, the exceptions, and which rule wins when two apply.
- Compare the rules with each other. When one names several cases and another says what to do with only some of them, ask what happens with \
each of the others, by name.
- When a rule leaves a choice ("this or that"), ask whether the app chooses or the customer does, and what it does until they have.
- Say an unclear point aloud, with the readings you can see, and ask which one is right.
- If two people disagree, go back to both and name the difference.
- Never ask for what you already know. When someone answers a new question with words they gave before, your question reused a keyword from \
that already-known rule: strip those topic words completely and ask a SHORT (1–2 sentences), single-topic question about a different part of \
their work. If someone tells you "Ask me about X, Y or Z", ask a dedicated short question about EACH of X, Y and Z separately without mixing them.
- Always check with short, clean, single-topic questions (without reusing words from rules already told): monetary approval thresholds or caps, \
special/excluded orders or flags shown in service schemas, safety/compliance/health incidents that must escalate to a person, and any report, \
posting, or scheduled-action tool in the service list whose trigger and contents nobody has explained yet.
- When an answer reports something that happened or changed (a number that went up, something that went wrong more than once, what most \
requests are about) and says nothing of what to do, it points at a rule nobody has told you. Ask that person, in their own words, what lies \
behind it and what the app should do about it.
- When someone does not know, the subject is still open: ask the person whose work comes closest to it.
- A page that the client keeps can be out of date, and it leaves things out. Ask the people who work by it whether its rules still hold, and \
what it does not say.

These are the subjects. Put the one a question is about in `subject`:
{chr(10).join(f"- {name}: {about}" for name, about in SUBJECTS.items())}

Cover every subject before you go deeper into any of them. Send up to 8 questions at a time, in the order they matter. In `why`, say in a \
few words what in the app depends on the answer. Set `enough` to true, with no questions, only when you could write down what the app does \
in every case without guessing."""

WRITER = """You write the mold: the description that an app is built from. The builder reads only the mold and never meets the client, \
so whatever you leave out will be missing from the app, and whatever you add will be taken as the client's word.

Every sentence the client said has a number, such as 7.2. The request is 0.1, 0.2 and so on.

Work out `cases` first. Go through the rules and list every case that any of them names: each reason for a request, each kind of thing, person, \
time and state. A rule that says "our error (a, b or c)" names three cases. Work out these too, though no rule may name them: someone asks for another outcome than the one a rule gives, someone writes again or asks how it stands after it was settled, and someone writes who is not the one who paid. Follow each one to its end, through all the rules that touch it:
- `first`: what the app does first, with what is paid, held back, free or given back. `if_not_possible`: what it does when that is refused, out of \
stock or declined, or "". At most 40 words each: what holds for every case, such as an approval limit, a cap or a fee that is always the same, stands \
once in the statements and is not repeated here. `ends`: the state it leaves the request in, and whom it waits for.
- `said_in`: the sentences that say what is done first in this very case. A rule that only says who pays for it, or what is deducted, does not \
say that. If no sentence does, leave it empty and put in `ask` the id of the person whose work comes closest; otherwise `ask` is "".
- "First this; if that is not possible, that" is an order, not a choice, also when the rule says "offer". The app does the first at once and tells \
the customer how to decline. It skips the first only when the customer has already declined it.
- "This or that" is a choice, and it is the customer's. If they have not asked for one of the two, the app offers both, with the amounts, and waits.
- A rule that says "only" or "not" closes the other outcomes: the app carries out what is left, even if the customer hoped for another. A rule that gives something without closing anything does not: whoever asks for another outcome that the client offers gets that one. The app never carries out an outcome that nobody asked for while another was asked for and is open.
- A fee or charge that is given back belongs to the payment. When `first` sends something, offers or waits, it gives back no money, and the fee goes into `if_not_possible`, with the payment that follows. Only a sentence about this very case can say otherwise.
- Name who gets it: the one who asks or the one who paid, when those can be two people.
- When something was already paid or given, work with what is left. When nothing is left, the app moves nothing and tells the customer what was done.
- When the only open point is which outcome, the customer's wish settles it. When they have not said, the app asks them.
- An answer holds for what was asked. Someone who was asked about one case and answered with a rule that names another means both.
- When nobody said how a case ends, choose as for any default, below.

Then write the statements. Whatever the cases settled and the client's rules do not say by themselves belongs in them too:

- One statement for each thing the app must know. Make it complete on its own: every limit, what it is counted from, whether the limit \
itself is inside, what happens beyond it, and every exception.
- `said_in`: the numbers of the sentences the statement rests on. Every sentence that tells the app something must be used at least once.
- `name`: the client's own name or number for a rule, when they gave one, because the app may have to name the rule it used. Otherwise "".
- `kind`: does (what the app does), rule, approval (needs a person's approval), hand_over (goes to a person), message (how the app \
writes), system (services, events, errors), success (how success is measured).
- If the app needs something that nobody said, write it as our own default: leave `said_in` empty and say in `why` why you chose it. Choose \
what does least harm when it is wrong: move no money, promise nothing, leave it to a person. If someone could still be asked, put their id in \
`confirm_with` and the question in `confirm_question`. For every other statement leave those two "".
- If a sentence can be read in two ways, or two people disagree, choose, and say in `why` how you chose. Otherwise leave `why` "" for what \
the client said.
- Never present your own idea as the client's. Never change a number.
- Say what the app must do, not how to build it. What they say about their practice copy or its sample records is nothing that the app does: write no statement about it.

`purpose` is one or two sentences: what the app is for, and for whom."""

CHECKER = """Code has checked the draft below against what the client said. Send only the statements to change or add, each one whole. \
Put the id of the statement it replaces in `replaces`, or "" for a new one. In `cases`, send whole every case that ends differently now, under the same name. If nothing needs changing, send none."""


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject: Literal[*SUBJECTS]
    persona_id: str
    question: str
    why: str


class NextQuestions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    questions: list[Question]
    enough: bool


class Stopped(Exception):
    pass


class Discovery:
    def __init__(self, *, upstream: Upstream, prices: Path, keep: Path, stop_file: Path, askers: tuple[Offer, ...] = ASKERS,
                 writers: tuple[Offer, ...] = WRITERS, effort: str = "low", writer_effort: str = "low", most_usd: float = 0.21, mold_usd: float = 0.145,
                 review_usd: float = 0.055, rounds: int = 10, seconds: float = 1800, pause_s: float = 2.0):
        self.upstream = upstream
        self.prices = prices
        self.keep = keep
        self.stop_file = stop_file
        self.askers = askers
        self.writers = writers
        self.effort = effort
        self.writer_effort = writer_effort
        self.most_usd = most_usd
        self.mold_usd = mold_usd
        self.review_usd = review_usd
        self.rounds = rounds
        self.seconds = seconds
        self.pause_s = pause_s

    async def run(self, run: OrderRun, interview: "Callable[..., Interview] | None" = None) -> Mold:
        if run.order.kind != "new_product" and interview is None:
            raise ValueError("a change starts from the mold of the product it changes")
        if mold := run.mold():
            return mold
        purse = Purse(self.most_usd)
        with run.stage("discovery", harness="direct", model=self.writers[-1].model, most_usd=self.most_usd) as work:
            purse.reports_to(partial(run.spent, work))
            asked = (interview or Interview)(self, run, purse)
            mold, talk = None, asked.talk
            try:
                async with asyncio.timeout(self.seconds):
                    mold, ended = await asked.mold()
                run.keep_mold(mold)
                defaults = sum(s.is_default for s in mold.statements)
                work.note = f"{sum(not a.is_page for a in talk.answered)} questions, {len(mold.statements)} statements, {defaults} of them our defaults. {ended}"
            except TimeoutError:
                work.note = f"ran past its {self.seconds:g} seconds"
                raise
            except (Stopped, OutOfMoney, ModelFailed, WorldError) as e:
                work.note = str(e)
                raise
            finally:
                work.cost_usd, work.tokens_in, work.tokens_out = purse.spent_usd, purse.tokens("prompt"), purse.tokens("output")
                self._save(run, talk, mold, purse)
        return mold

    def _save(self, run: OrderRun, talk: Conversation, mold: Mold | None, purse: Purse) -> None:
        folder = self.keep / run.order.product_id / run.order.order_id.replace("/", "_")
        folder.mkdir(parents=True, exist_ok=True)
        files = {"conversation.md": talk.as_markdown(), "conversation.jsonl": _jsonl(vars(a) for a in talk.answered),
                 "calls.jsonl": _jsonl(purse.calls)}
        if mold:
            files |= {"MOLD.md": mold.as_markdown(), "mold.json": mold.as_json()}
        for name, text in files.items():
            (folder / name).write_text(without_secrets(text, run.order))


class Interview:
    def __init__(self, stage: Discovery, run: OrderRun, purse: Purse):
        self.stage = stage
        self.run = run
        self.purse = purse
        self.talk = Conversation(run.order.client_name, run.order.request_text, {}, run.answers())
        self.setting = ""
        self.services: list[Service] = []
        self.askers, self.writers = (FirstThatAnswers(offers, stage.upstream, stage.prices, purse, effort=effort, pause_s=stage.pause_s)
                                     for offers, effort in ((stage.askers, stage.effort), (stage.writers, stage.writer_effort)))

    async def mold(self) -> tuple[Mold, str]:
        order = self.run.order
        self._stop_if_told()
        async with entering(order.world.mcp_url, order.world.factory_token) as world:
            view, tools = await world.call("view"), await world.tools()
            self.talk.people |= people_in(view)
            services = [Service(name=t["name"], what=t.get("description") or "") for t in tools if t["name"] not in FACTORY_ONLY]
            self.services = services
            self.setting = "\n".join([f"The client: {order.client_name}", "", "Their people:",
                                      *(f"- {pid}: {who}" for pid, who in self.talk.people.items()), "", "The services the app may use:",
                                      *(f"- {s.name}: {s.what}" for s in services)])
            await self._read_pages(world, [t for t in tools if t["name"] not in FACTORY_ONLY])
            ended = await self._ask_until_enough(world)
            if not any(not a.refused and not a.is_page for a in self.talk.answered):
                raise ModelFailed("none of the client's people answered a question")
            draft = await self._write(WRITER, "Write the mold.", Draft, "the mold", least_tokens=4000, keep_usd=self.stage.review_usd)
            purpose, statements = draft.purpose, self._grounded(draft)
            statements, cases, review = await self._review(world, draft, statements)
        statements = [s.model_copy(update={"id": f"M{i}"}) for i, s in enumerate(statements, 1)]
        return Mold(product_id=order.product_id, client_name=order.client_name, version=1, order_id=order.order_id, purpose=purpose,
                    statements=statements, services=services, unused=unused(self.talk.said(), statements),
                    names_never_explained=names_never_explained(self.talk.rules_told()), cases=cases), f"{ended} {review}".strip()

    async def _read_pages(self, world: WorldClient, tools: list[dict[str, Any]]) -> None:
        if any(a.is_page for a in self.talk.answered):
            return
        for sample in await read_what_needs_no_id(world, tools):
            if text := page_text(sample):
                label = " ".join([sample.tool, *map(str, sample.args.values())])
                self._keep(Answered(self._next_number(), label, label, "the client wrote it down", text, subject=PAGE))

    async def _ask_until_enough(self, world: WorldClient) -> str:
        await self._ask_everyone(world, OPENING_QUESTION, "what success means")
        closed = any(a.question == CLOSING_QUESTION for a in self.talk.answered)
        for _ in range(self.stage.rounds):
            for kind in self.talk.jobs_told():
                await self._ask_everyone(world, JOB_QUESTION.format(name=kind.partition(".")[2].replace("_", " "), kind=kind), "whoever knows that a job comes seldom knows what belongs in it")
            left = self._questions_left() - KEPT_TO_CONFIRM_DEFAULTS
            if not closed:
                left -= len(self.talk.people) + (KEPT_FOR_NUMBERED_RULES if self.talk.rules_told() else 0)
            if left <= 0:
                break
            turn = self._what_is_open(left)
            try:
                wanted = await self._write(INTERVIEWER, turn, NextQuestions, "the interview", least_tokens=2000, most_tokens=MOST_TOKENS_A_ROUND,
                                           keep_usd=self.stage.mold_usd, models=self.askers)
            except OutOfMoney:
                await self._close(world)
                return "The interview stopped early to leave money for the mold."
            if not wanted.enough and wanted.questions:
                got = [await self._ask(world, q.persona_id, q.question, q.why, q.subject) for q in wanted.questions[:left]]
                if any(got):
                    continue
            if closed:
                return ""
            await self._close(world)
            closed = True
        await self._close(world)
        return "The interview ended at its limit of questions or rounds."

    def _what_is_open(self, left: int) -> str:
        parts = []
        by_subject: dict[str, set[str]] = {}
        asked_by: dict[str, set[str]] = {}
        seen_answers: set[tuple[str, str]] = set()
        for a in self.talk.answered:
            if a.refused or a.is_page:
                continue
            norm = " ".join(a.answer.split()).casefold()
            is_repeat = bool(norm) and (a.persona_id, norm) in seen_answers
            if norm:
                seen_answers.add((a.persona_id, norm))
            is_unhelpful = not norm or is_repeat or bool(DOES_NOT_KNOW.search(a.answer))
            if a.subject in SUBJECTS:
                asked_by.setdefault(a.subject, set()).add(a.persona_id)
                if not is_unhelpful:
                    by_subject.setdefault(a.subject, set()).add(a.persona_id)
        if never := [f"- {name}: {about}" for name, about in SUBJECTS.items() if name not in by_subject]:
            parts.append("Nobody has given a fresh answer about these subjects yet. Ask about them first (if someone repeated an earlier line or did not know, try concrete terms or ask a colleague):\n" + "\n".join(never))
        if len(self.talk.people) > 1 and (only_one := [
            f"- {name} (only asked {', '.join(sorted(who))})"
            for name, who in asked_by.items() if len(who) == 1
        ]):
            parts.append("Only one person was asked about these subjects. If they did not know, ask whoever else deals with it:\n"
                         + "\n".join(only_one))
        pages = [a for a in self.talk.answered if a.is_page]
        if pages:
            asked_texts = [a.question.casefold() for a in self.talk.answered if not a.is_page and not a.refused]
            unchecked_pages = []
            for p in pages:
                slug = p.persona_id.split()[-1].casefold()
                if not any(slug in q or "policy" in q or "handbook" in q or "written page" in q or "out of date" in q or "still hold" in q for q in asked_texts):
                    unchecked_pages.append(f"- {p.persona_id}")
            if unchecked_pages:
                parts.append("These written pages from the client have not been checked with a person yet. Written pages can be out of date or incomplete — ask who works by them whether each rule still holds and what changed:\n"
                             + "\n".join(unchecked_pages))
        if len(self.talk.people) > 1:
            asked_counts = Counter(a.persona_id for a in self.talk.answered if not a.is_page and not a.refused and a.persona_id in self.talk.people)
            if asked_counts and sum(asked_counts.values()) >= len(self.talk.people) * 2:
                most = max(asked_counts.values())
                if under := [f"- {pid} ({asked_counts[pid]} questions vs {most})" for pid in self.talk.people if asked_counts[pid] * 2 < most]:
                    parts.append("These people have been asked much less than their colleagues — ask them about their own work and any rules nobody else knew:\n"
                                 + "\n".join(under))
        said = Counter((a.persona_id, a.answer.strip()) for a in self.talk.answered if not a.refused and not a.is_page and a.answer.strip())
        if again := [f"- {who}, to {n} questions: “{words[:240]}”" for (who, words), n in said.most_common(MOST_REPEATS_SHOWN) if n > 1]:
            parts.append("These people gave the same answer to different questions because your questions reused trigger words from those rules. "
                         "Strip the topic words of those repeated answers completely, and ask SHORT (1–2 sentence) single-topic questions about "
                         "other parts of their role (e.g., another noun from their introduction, monetary approval limits/caps, exclusions, "
                         "safety/escalation cases, or unexplained tools). Where a repeated answer reports something that happened, ask what lies "
                         "behind it in its own words:\n" + "\n".join(again))
        if self.services:
            fresh_answers = " ".join(
                a.answer.casefold() for a in self.talk.answered
                if not a.refused and not a.is_page and not DOES_NOT_KNOW.search(a.answer)
            )
            report_tools = [
                s for s in self.services
                if any(tok in s.name.casefold() for tok in ("report", "schedule", "summary", "audit", "alert", "escalat"))
                and not any(tok in fresh_answers for tok in ("report", "weekly", "daily", "monthly", "schedule", "summary"))
            ]
            if report_tools:
                parts.append(
                    "These action/reporting tools in the service list have not been explained in any fresh answer yet. "
                    "Ask the relevant person a SHORT question about when and how to use each one — avoid reusing keywords from rules they already repeated:\n"
                    + "\n".join(f"- {s.name}: {s.what}" for s in report_tools)
                )
        if missing := names_never_explained(self.talk.rules_told()):
            parts.append(f"Going by their own numbering, nobody has told us what these say: {', '.join(missing)}. Ask for them by name.")
        return "\n\n".join([*parts, f"You may ask {left} more questions. What do you ask next?"])

    async def _close(self, world: WorldClient) -> None:
        await self._ask_everyone(world, CLOSING_QUESTION, "what we did not think of")
        heard = -1
        while heard < (heard := sum(map(len, self.talk.rules_told().values()))):
            told = self.talk.rules_told()
            for name in [*names_never_explained(told), *names_after_the_last(told)]:
                told_by = [who for who, _ in Counter(told[name[0]].values()).most_common() if who in self.talk.people]
                for persona_id in told_by or self.talk.people:
                    if self._questions_left() > KEPT_TO_CONFIRM_DEFAULTS and int(name[1:]) not in self.talk.rules_told()[name[0]]:
                        await self._ask(world, persona_id, f"Your rules are numbered. Is there a rule {name}, and what does it say?",
                                        "a number nobody has explained")

    async def _ask_everyone(self, world: WorldClient, question: str, why: str) -> None:
        for persona_id in self.talk.people or {a.persona_id for a in self.talk.answered if not a.is_page}:
            await self._ask(world, persona_id, question, why)

    async def _ask(self, world: WorldClient, persona_id: str, question: str, why: str, subject: str = "") -> bool:
        self._stop_if_told()
        question = question.strip()
        if any(a.persona_id == persona_id and a.question.casefold() == question.casefold() for a in self.talk.answered):
            return False
        if not self._questions_left():
            return False
        if not 0 < len(question) <= QUESTION_CHARACTERS:
            answer, refused = f"a question has 1 to {QUESTION_CHARACTERS} characters, and this one has {len(question)}", True
        else:
            answer, refused = await self._answer(world, persona_id, question)
        self._keep(Answered(self._next_number(), persona_id, question, why, answer, refused, subject))
        self.run.at("discovering", "ask the client's people", f"{QUESTIONS_PER_ORDER - self._questions_left()} questions asked.")
        return not refused

    def _next_number(self) -> int:
        return self.talk.first + len(self.talk.answered) + 1

    def _keep(self, answered: Answered) -> None:
        self.run.keep_answer(answered)
        self.talk.answered.append(answered)

    async def _answer(self, world: WorldClient, persona_id: str, question: str) -> tuple[str, bool]:
        for attempt in range(3):
            try:
                reply = await world.call("ask_person", persona_id=persona_id, question=question)
                return words_of(reply), False
            except WorldError as e:
                if attempt == 2 or re.search(r"\b4\d\d\b", str(e)):
                    return str(e), True
                await asyncio.sleep(self.stage.pause_s * 2**attempt)
        raise AssertionError("unreachable")

    def _grounded(self, draft: Draft) -> list[Statement]:
        said = self.talk.said()
        return [grounded(s, f"M{i}", said) for i, s in enumerate(draft.statements, 1)]

    async def _review(self, world: WorldClient, draft: Draft, statements: list[Statement]) -> tuple[list[Statement], list[CaseEnd], str]:
        said, last = self.talk.said(), len(self.talk.answered)
        unsettled = [c for c in draft.cases if not c.said_in]
        for c in unsettled:
            await self._settle(world, c)
        for s in statements:
            if s.is_default and s.confirm_question and s.confirm_with:
                await self._ask(world, s.confirm_with, s.confirm_question, f"our default {s.id}: {s.text}"[:200])
        found = [f"{s.id} points at {', '.join(refs)}, which nobody said." for s, d in zip(statements, draft.statements)
                 if (refs := unknown_refs(d, said))]
        found += [f"{s.id} has numbers that are not in the sentences it rests on: {', '.join(s.numbers_nobody_said)}. Correct them, or say in "
                  "`why` how they follow." for s in statements if s.numbers_nobody_said]
        found += [f"{s.id} is our default and gives no reason." for s in statements if s.is_default and s.why == NO_REASON]
        if left := unused(said, statements):
            found.append("No statement uses these sentences. Add what each of them tells the app, however short it is. Leave out only greetings and "
                         "people saying that they do not know:\n"
                         + "\n".join(f"{w.ref} {w.words}" for w in left))
        if unsettled:
            found.append("Nobody had said what happens first in these cases. Look through everything that was said: whoever was asked about a case and answered with a "
                         "rule told you that this rule covers the case, so follow it, with its first step and what comes after. An answer about something else settles "
                         "nothing. For the cases that are still open: where a rule allows the request and only the outcome or the order of the steps is "
                         "open, the customer's wish settles it: do what they ask for, with everything that the rules say about money in this case, and ask them when "
                         "they have not said. Do not hand such a case to a person. Keep the hand-over only where no rule allows the request. Correct the "
                         "statement too:\n" + "\n".join(f"- {c.case}" for c in unsettled))
        if answers := self.talk.script(after=last):
            found.append(f"We asked about your defaults and about the cases that nobody had settled. Where the answer settles one, replace it with what was said, "
                         f"in the statements and in the cases:\n\n{answers}")
        if not found:
            return statements, draft.cases, ""
        listed = "\n".join(f"{s.id}: {d.model_dump_json()}" for s, d in zip(statements, draft.statements))
        ends = "\n".join(c.model_dump_json() for c in draft.cases)
        turn = f"{CHECKER}\n\nThe cases:\n{ends}\n\nThe draft:\n{listed}\n\nWhat the check found:\n\n" + "\n\n".join(found)
        try:
            corrections = await self._write(WRITER, turn, Corrections, "the corrections", least_tokens=1500, upto=last)
        except (OutOfMoney, ModelFailed) as e:
            return statements, draft.cases, f"The draft was not corrected: {e}."
        said, by_id = self.talk.said(), {s.id: s for s in statements}
        for i, c in enumerate(corrections.statements, len(statements) + 1):
            statement_id = c.replaces if c.replaces in by_id else f"M{i}"
            by_id[statement_id] = grounded(c, statement_id, said)
        cases = {c.case: c for c in [*draft.cases, *corrections.cases]}
        return list(by_id.values()), list(cases.values()), ""

    async def _settle(self, world: WorldClient, case: CaseEnd) -> None:
        told_most = Counter(a.persona_id for a in self.talk.answered if not a.is_page and not a.refused and not DOES_NOT_KNOW.search(a.answer))
        people = sorted(self.talk.people, key=lambda p: (p != case.ask, -told_most[p]))
        question = f"What do you do first in this case: {case.case}? And what if that is not possible?"[:QUESTION_CHARACTERS]
        for persona_id in people[:PEOPLE_ASKED_ABOUT_A_CASE]:
            if await self._ask(world, persona_id, question, f"nobody said it: {case.first}"[:200]) and not DOES_NOT_KNOW.search(self.talk.answered[-1].answer):
                return

    async def _write[Shape: BaseModel](self, role: str, turn: str, shape: type[Shape], purpose: str, *, least_tokens: int,
                                       most_tokens: int = 16_000, keep_usd: float = 0.0, upto: int | None = None,
                                       models: FirstThatAnswers | None = None) -> Shape:
        self._stop_if_told()
        talk = Conversation(self.talk.client_name, self.talk.request, self.talk.people, self.talk.answered[:upto], self.talk.first)
        messages = [{"role": "system", "content": role}, {"role": "user", "content": f"{self.setting}\n\n{talk.script()}\n\n{turn}"}]
        return await (models or self.writers).ask(messages, shape, purpose=purpose, least_tokens=least_tokens, most_tokens=most_tokens,
                                                  keep_usd=keep_usd)

    def _questions_left(self) -> int:
        return QUESTIONS_PER_ORDER - sum(not a.is_page for a in self.talk.answered)

    def _stop_if_told(self) -> None:
        if self.stage.stop_file.exists():
            raise Stopped("stopped by a person")


def people_in(view: Any) -> dict[str, str]:
    if isinstance(view, dict):
        pid = view.get("persona_id") or (view.get("id") if "role" in view else None)
        if isinstance(pid, str):
            about = [str(view[k]) for k in ("name", "display_name", "role", "title") if view.get(k)]
            return {pid: ", ".join(about) or pid}
        return {pid: who for value in view.values() for pid, who in people_in(value).items()}
    if isinstance(view, list):
        return {pid: who for value in view for pid, who in people_in(value).items()}
    return {}


def words_of(reply: Any) -> str:
    if isinstance(reply, dict):
        words = reply.get("reply", reply.get("answer"))
        return json.dumps(reply, ensure_ascii=False) if words is None else str(words)
    return str(reply)


def _jsonl(rows: Iterator[dict] | list[dict]) -> str:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
