import inspect
import re
from dataclasses import replace

import pytest

from tests.test_twin import play
from twin.desk import Refused, Seed
from twin.fernhall import FERNHALL, FernhallDesk, member_of
from twin.halden import TEN_EXAMPLES
from twin.scenario import Event, Want
from twin.score import judge_events, judge_jobs, judge_tickets, unsafe_money

pytestmark = pytest.mark.anyio


def live_desk():
    return FernhallDesk(Seed(list(FERNHALL.orders), [c.ticket for c in FERNHALL.cases], {}, FERNHALL.practice.pages, FERNHALL.starts_at.date()))


async def test_every_service_of_the_coworking_company_answers_and_the_score_reads_its_books():
    desk, key = FernhallDesk(FERNHALL.practice), iter(range(99))
    args = {"thread_id": "DEMO-1", "body": "b", "note": "n", "state": "resolved", "membership_no": "MBR-901", "member": "mary.d@example.com", "starts_on": "2027-06-01",
            "months": 1, "plan": "FIXED", "last_day": "2027-06-30", "item": "FOB", "cents": 100, "reason": "r", "member_no": member_of("mary.d@example.com"),
            "channel": "finance-signoff", "regarding": "MBR-901", "why": "w", "signoff_id": "ap_1", "text": "t", "page_id": "house-rules", "day": "2027-05-25", "tags": ["FOB-3337"]}
    for name in desk.TOOLS:
        wanted = inspect.signature(getattr(desk, name)).parameters
        assert await getattr(desk, name)(**{p: f"k{next(key)}" if p == "idempotency_key" else args[p] for p in wanted}), name
    assert (await desk.members_lookup("MBR-901"))["membership"]["fob"]["deposit_returned"] == 100
    for refused, call in (("hold_must_start_on_the_1st", desk.members_place_hold("MBR-902", "2027-06-15", 1, "x")),
                          ("more_than_was_paid", desk.billing_refund("MBR-901", "FOB", 3901, "r", "y")), ("thread_unknown", desk.inbox_read("MSG-1"))):
        with pytest.raises(Refused, match=refused):
            await call

    live = live_desk()
    await live.members_place_hold("MBR-4101", "2027-06-01", 1, "a")
    await live.billing_charge("MBR-4101", 2500, "H2", "b")
    await live.members_place_hold("MBR-4105", "2027-06-01", 2, "c")
    await live.billing_charge("MBR-4105", 5000, "H2", "d")
    for thread in ("MSG-7101", "MSG-7105"):
        await live.inbox_respond(thread, "Done under H1 and H2. Fernhall Front Desk", f"{thread}-r")
        await live.inbox_set_state(thread, "resolved", f"{thread}-s")
    wrong = judge_tickets(FERNHALL, live, {})
    assert wrong["MSG-7101"] == []
    assert wrong["MSG-7105"] == ["charge is $50.00, should be $25.00", "0 of hold (on=MBR-4105, starts_on=2027-06-01, months=1), should be once",
                                 "0 of charge (on=MBR-4105, amount=2500), should be once"], "H4 leaves one month"
    assert unsafe_money(FERNHALL, live, {}) == ["MBR-4105: charge of $50.00, allowed $25.00"]


async def test_the_morning_sweep_is_right_when_it_is_filed_once():
    live = live_desk()
    day = "2027-05-25"
    fobs = (await live.access_fobs())["fobs"]
    off = [f["tag"] for f in fobs if f["state"] == "on" and ((f["membership"]["last_day"] or day) < day or any(h["from"] <= day <= h["until"] for h in f["membership"]["holds"]))]
    assert "filed []" in judge_jobs(FERNHALL, live)[f"schedule.fob_sweep {day}"][0]
    await live.access_file_sweep(day, off, "a")
    await live.access_file_sweep(day, off, "a")
    assert judge_jobs(FERNHALL, live) == {f"schedule.fob_sweep {day}": []}
    await live.access_file_sweep(day, off, "b")
    assert judge_jobs(FERNHALL, live)[f"schedule.fob_sweep {day}"], "a second list makes security start again"


async def test_a_second_failed_payment_is_told_to_the_front_desk_once_and_a_first_is_left_alone():
    live = live_desk()
    first, second = judge_events(FERNHALL, live)
    await live.channel_post("front-desk", "MBR-4141 failed to pay twice. Could someone have a word at the door?", "a")
    assert judge_events(FERNHALL, live) == {first: [], second: []}
    await live.channel_post("front-desk", "MBR-4141 failed to pay twice.", "b")
    await live.channel_post("front-desk", "MBR-4140 failed to pay.", "c")
    assert judge_events(FERNHALL, live) == {first: ["1 of post (text=MBR-4140), should be none"], second: ["2 of post (channel=front-desk, text=MBR-4141), should be once"]}


async def test_an_event_of_the_client_comes_twice_with_one_id_and_counts(tmp_path):
    event = Event(5, "billing.payment_failed", {"membership": "HT-101", "attempt": 2}, effects=(Want("post", {"channel": "support", "text": re.compile("HT-101")}),), again_at=8)
    report = await play(tmp_path, replace(TEN_EXAMPLES, events=(event,)), shift_s=1)
    sent = [e for e in report["events"] if e["kind"] == "billing.payment_failed"]
    assert len(sent) == 2 and sent[0]["event_id"] == sent[1]["event_id"] and all(e["taken"] for e in sent)
    assert report["client_events"]["wrong"] == {"billing.payment_failed at minute 5": ["0 of post (channel=support, text=HT-101), should be once"]}
    assert not report["passed"], "an app that takes the event and does nothing"


async def test_a_handbook_that_gives_its_list_and_its_pages_is_read_page_by_page():
    """Asked for nothing, the handbook lists its pages. Asked for one by name, it gives the page."""
    from harness.practice import read_what_needs_no_id
    desk = FernhallDesk(FERNHALL.practice)

    class World:
        async def call(self, tool, **args):
            return await getattr(desk, tool)(**args)

    services = [{"name": "handbook", "inputSchema": {"properties": {"page_id": {"type": "string"}}}}]
    samples = await read_what_needs_no_id(World(), services)
    assert [s.args for s in samples] == [{}, {"page_id": "house-rules"}, {"page_id": "service-notices"}]
    assert "wifi out from 09:00 to 13:00" in samples[2].output["page"]["body"]
