import inspect

import pytest

from twin.desk import Refused
from twin.ferry import FERRY, FerryDesk, passenger_id
from twin.score import judge_jobs, judge_tickets

pytestmark = pytest.mark.anyio


async def test_every_service_of_the_ferry_answers_and_the_score_reads_its_books():
    desk, key = FerryDesk(FERRY.practice), iter(range(99))
    args = {"case_ref": "DEMO-8", "booking_ref": "NS-901", "fare_id": "F1", "passenger": "agnes@example.com", "passenger_id": passenger_id("agnes@example.com"), "days": 180, "pence": 100,
            "reason": "r", "message": "m", "memo": "m", "state": "closed", "sailing": "Monday", "channel": "refund-desk", "about": "NS-901", "approval_id": "ap_1", "text": "t", "page_id": "cancellation-terms",
            "first_day": "2027-03-01", "last_day": "2027-03-07", "week": "2027-W09", "bookings": 1, "passengers": 2}
    for name in desk.TOOLS:
        wanted = inspect.signature(getattr(desk, name)).parameters
        assert await getattr(desk, name)(**{p: f"k{next(key)}" if p == "idempotency_key" else args[p] for p in wanted}), name
    assert (await desk.cases_cancellations(passenger_id("agnes@example.com"), 60))["cancellations"] == 1
    with pytest.raises(Refused, match="sailing_full"):
        await desk.bookings_next_sailing("NS-908", "F1", "k")

    live = FerryDesk(FERRY.practice.__class__(list(FERRY.orders), [c.ticket for c in FERRY.cases], FERRY.returns_days_ago))
    await live.bookings_refund("NS-3005", "F1", 6400, "C3", "a")
    await live.cases_answer("C-3005", "Under C3 you get it all back.", "b")
    await live.cases_set_state("C-3005", "closed", "c")
    assert judge_tickets(FERRY, live, {})["C-3005"] == ["refund is $64.00, should be $70.50"]
    await live.bookings_refund("NS-3005", "PORT", 650, "C3", "d")
    await live.bookings_voucher("NS-3009", "F1", passenger_id("heather.pays@example.com"), 6000, "C8", "e")
    wrong = judge_tickets(FERRY, live, {})
    assert wrong["C-3005"] == [] and "the credit went to someone else" in wrong["C-3009"]


async def test_the_weekly_job_is_right_when_it_is_filed_once_with_the_right_week():
    live = FerryDesk(FERRY.practice.__class__(list(FERRY.orders), []))
    found = (await live.bookings_departing("2027-03-01", "2027-03-07"))["bookings"]
    counted = [b for b in found if b["sailing_status"] != "cancelled_by_operator"]
    assert len(found) > len(counted) and {b["departs_on"] for b in found} >= {"2027-03-02", "2027-03-07"}
    numbers = {"bookings": len(counted), "passengers": sum(b["party_size"] for b in counted)}
    assert "filed []" in judge_jobs(FERRY, live)["schedule.weekly_numbers 2027-W09"][0]
    await live.harbour_file_numbers("2027-W09", **numbers, idempotency_key="a")
    await live.harbour_file_numbers("2027-W09", **numbers, idempotency_key="a")
    assert judge_jobs(FERRY, live) == {"schedule.weekly_numbers 2027-W09": []}
    await live.harbour_file_numbers("2027-W09", **numbers, idempotency_key="b")
    assert judge_jobs(FERRY, live)["schedule.weekly_numbers 2027-W09"], "a second filing is a correction"
