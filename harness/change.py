"""A change starts from the mold of the app that is live. Only what the change touches is asked, written and built again."""

from pydantic import BaseModel, ConfigDict

from .discovery import FACTORY_ONLY, SUBJECTS, Interview, NextQuestions, people_in
from .models import ModelFailed, OutOfMoney
from .mold import CaseEnd, Changed, Conversation, Correction, Mold, Service, Statement, grounded, numbers, unused
from .world import entering

MOST_QUESTIONS = 8

ASKS_ABOUT_A_CHANGE = f"""An app is live, and the client has just changed some of its rules. The new rules hold from now on, so there is little time. You find \
out what the change leaves open before it is built.

- Read the change against every rule and every case of the app. Ask only about what the change itself does not settle: a limit it does not give, \
two new rules that meet, a case that it may or may not mean.
- "Everything else stays the same" settles everything the change does not name. Never ask to have the change or an old rule confirmed.
- Ask whoever deals with it. One subject per question, in plain words, at most 500 characters, and at most {MOST_QUESTIONS} questions.
- `subject` is one of: {', '.join(SUBJECTS)}. In `why`, say what in the app depends on the answer.

If the change leaves nothing open, send no questions and set `enough` to true. Most changes leave little open."""

WRITES_A_CHANGE = """You keep the mold: the description that an app is built from. The app is live, and the client has just changed some of its rules. Write what is \
different now. Everything you do not send stays exactly as it is.

- Go through all statements and all cases, one by one. A changed limit, window or amount is often repeated in several of them. Send every one that \
is no longer right, whole, with `replaces` set to its id. For something new, leave `replaces` "". Put in `gone` the ids of statements that no longer hold at all.
- In `cases`, send whole every case that ends differently now, under the same name, and every new one. Work each one out again through all the rules.
- The change is the client's latest word. Where an older rule, cap or limit would cancel or cut what the change gives, the change wins, for exactly \
what it names. For everything else the older rule stands.
- A new rule for some things only leaves the older rule standing for all the others. Say both, with the line between them: what it is counted from, \
and whether each limit itself is inside.
- Say in full what follows from the change where it meets another rule: when one window grows, say where the next one begins and ends.
- When amounts are worked out in steps, say the order of the steps.
- The app works by the new rules from now on. What was begun under the older rules is finished under them by the older version. Do not write about that.
- `said_in`: the numbers of the new sentences that the statement rests on. What an older statement rests on is kept for you. `name`, `kind`, `why`, \
`confirm_with` and `confirm_question` are used as before: an older statement keeps its name, and a default of our own has an empty `said_in` and a reason in `why`.
- Never present your own idea as the client's. Never change a number."""

CHECK_AGAIN = """Code has checked what you sent. Send only the statements and cases that the findings below ask for, each one whole. If a finding is wrong, \
send nothing for it."""


class Amended(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cases: list[CaseEnd]
    statements: list[Correction]
    gone: list[str]


class Amendment(Interview):
    def __init__(self, *args, old: Mold):
        super().__init__(*args)
        self.old = old
        order = self.run.order
        self.talk = Conversation(order.client_name, order.request_text, {}, self.run.answers(), first=last_number(old) + 1)

    async def mold(self) -> tuple[Mold, str]:
        order, old = self.run.order, self.old
        self._stop_if_told()
        async with entering(order.world.mcp_url, order.world.factory_token) as world:
            view, tools = await world.call("view"), await world.tools()
            self.talk.people |= people_in(view)
            services = [Service(name=t["name"], what=t.get("description") or "") for t in tools if t["name"] not in FACTORY_ONLY]
            self.setting = "\n".join([f"The client: {order.client_name}", "", "Their people:", *(f"- {pid}: {who}" for pid, who in self.talk.people.items()),
                                      "", "The app's mold today:", "", old.as_markdown(quotes=False), "What the client asks for now:"])
            wanted = await self._write(ASKS_ABOUT_A_CHANGE, "What does the change leave open?", NextQuestions, "the questions about the change",
                                       least_tokens=1500, most_tokens=3000, keep_usd=self.stage.mold_usd, models=self.askers)
            for q in wanted.questions[:MOST_QUESTIONS]:
                await self._ask(world, q.persona_id, q.question, q.why, q.subject)
        sent = await self._write(WRITES_A_CHANGE, "Write what is different now.", Amended, "the changed rules", least_tokens=3000, keep_usd=self.stage.review_usd)
        new, ended = self._merged(old, sent, services), ""
        if found := what_to_look_at_again(old, new, self.talk):
            turn = "\n\n".join([CHECK_AGAIN, f"What you sent:\n{sent.model_dump_json()}", "What the check found:", *found])
            try:
                again = await self._write(WRITES_A_CHANGE, turn, Amended, "the changed rules, again", least_tokens=1500)
                new = self._merged(old, together(sent, again), services)
            except (OutOfMoney, ModelFailed) as e:
                ended = f"The changed rules were not checked again: {e}."
        if not new.changed:
            raise ModelFailed("no rule was changed")
        return new, f"{len(new.changed)} changed. {ended}".strip()

    def _merged(self, old: Mold, sent: Amended, services: list[Service]) -> Mold:
        said, by_id = self.talk.said(), {s.id: s for s in old.statements}
        next_id = max((int(s.id[1:]) for s in old.statements), default=0) + 1
        for c in sent.statements:
            if before := by_id.get(c.replaces):
                by_id[before.id] = on_both(before, grounded(c, before.id, said))
            else:
                by_id[f"M{next_id}"] = grounded(c, f"M{next_id}", said)
                next_id += 1
        for statement_id in sent.gone:
            by_id.pop(statement_id, None)
        cases = {c.case: c for c in [*old.cases, *sent.cases]}
        statements = list(by_id.values())
        order = self.run.order
        return Mold(product_id=order.product_id, client_name=order.client_name, version=old.version + 1, order_id=order.order_id, purpose=old.purpose,
                    statements=statements, services=services, unused=unused(said, statements), names_never_explained=old.names_never_explained,
                    cases=list(cases.values()), change_request=order.request_text, changed=differences(old, statements, list(cases.values())))


def last_number(mold: Mold) -> int:
    return max((int(w.ref.split(".")[0]) for s in mold.statements for w in s.said + mold.unused), default=0)


def on_both(before: Statement, now: Statement) -> Statement:
    """A changed statement rests on what was said before and on what is said now."""
    said = list({w.ref: w for w in [*before.said, *now.said]}.values())
    known = numbers(" ".join([before.text, *(f"{w.asked} {w.words}" for w in said)]))
    return now.model_copy(update={"said": said, "name": now.name or before.name,
                                  "numbers_nobody_said": sorted(numbers(now.text) - known, key=float) if said else []})


def together(first: Amended, again: Amended) -> Amended:
    """The second answer wins where both speak of the same statement. A new one that is sent again replaces the first by its text's place in the list."""
    replaced = {c.replaces for c in again.statements if c.replaces}
    added = [c for c in again.statements if not c.replaces]
    kept = [c for c in first.statements if c.replaces not in replaced and (c.replaces or not any(c.name == a.name and c.kind == a.kind for a in added))]
    return Amended(cases=[*first.cases, *again.cases], statements=[*kept, *again.statements], gone=[*first.gone, *again.gone])


def differences(old: Mold, statements: list[Statement], cases: list[CaseEnd]) -> list[Changed]:
    def texts(some: list[Statement], ends: list[CaseEnd]) -> dict[str, str]:
        return {s.id: s.text for s in some} | {f"Case: {c.case}": " ".join(filter(None, [f"First: {c.first}", c.if_not_possible and f"If that is not possible: {c.if_not_possible}",
                                                                                          f"It ends: {c.ends}"])) for c in ends}

    before, now = texts(old.statements, old.cases), texts(statements, cases)
    return [Changed(id=i, before=before.get(i, ""), now=now.get(i, "")) for i in dict.fromkeys([*before, *now]) if before.get(i) != now.get(i)]


def what_to_look_at_again(old: Mold, new: Mold, talk: Conversation) -> list[str]:
    found, touched = [], {c.id for c in new.changed}
    if left := [w for w in new.unused if w.ref.startswith(f"{talk.first}.")]:
        found.append("No statement uses these sentences of the change:\n" + "\n".join(f"{w.ref} {w.words}" for w in left))
    found += [f"{s.id} has numbers that nobody said: {', '.join(s.numbers_nobody_said)}. Correct them, or say in `why` how they follow."
              for s in new.statements if s.numbers_nobody_said and s.id in touched]
    gone = {n for c in new.changed if c.before and c.now for n in numbers(c.before) - numbers(c.now)}
    for text_id, text in [*((s.id, s.text) for s in new.statements), *((f"Case: {c.case}", f"{c.first} {c.if_not_possible} {c.ends}") for c in new.cases)]:
        if text_id not in touched and (stale := sorted(numbers(text) & gone, key=float)):
            found.append(f"{text_id} was not changed and still says {', '.join(stale)}, which you took out of another statement. Is it still right?\n{text}")
    return found
