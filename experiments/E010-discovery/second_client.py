from datetime import datetime, timedelta, timezone

from twin.desk import Seed
from twin.scenario import Person, Scenario

REQUEST = (
    "We rent rehearsal rooms to bands, by the hour, in one building. Around 250 booking messages a week come in and my two front-desk people "
    "cannot keep up. We want software that reads each message, books, moves or cancels, takes or returns the deposit, and writes back. "
    "Anything unusual should come to us. We will be happy when the desk only sees the unusual ones and nobody turns up to a room that is taken.")

PEOPLE = (
    Person("lena", "Lena Fox", "owner", (
        (r"success|measure|goal|target|happy|good look", "Eight in ten messages handled without the desk, and no double bookings, ever."),
        (r"approv|sign.?off|limit|threshold|large|above|discount", "P7: giving back more than $120 in one go needs my yes first. $120 is fine without me."),
        (r"person|human|hand|escalat|desk|unusual|complain|injur|legal|damage", "P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk. The app only says that we got the message."),
        (r"ban|block|refus|not allowed|never|blacklist|trust|owe|unpaid", "P9: a band that still owes us money cannot book until it has paid."))),
    Person("marco", "Marco Silva", "front desk lead", (
        (r"cancel|call off|refund|give back|return.*deposit|deposit.*return", "P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough."),
        (r"move|resched|change.*(time|date|booking)|another (day|time)", "P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation."),
        (r"deposit|pay|price|cost|charge|fee", "P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm."),
        (r"no.?show|late|turn up|arriv", "P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept."),
        (r"under.?18|minor|young|age|school|teen|child|kid", "P5: under-18s need an adult's name and phone number on the booking."),
        (r"drum|loud|noise|neighbo|quiet|sunday|hours|open|curfew|room", "P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked."),
        (r"missing|unclear|which room|no date|not say|identif|who is", "If the date, the hours or the band's name is missing, ask for it and hold nothing."),
        (r"reply|replies|tone|write|sign|message.*(say|contain|include)", "We write like friends, short, always with the room, the day and the hours, and sign \"The Marrow Lane desk\"."))),
    Person("iris", "Iris Wu", "keeps the books and the systems", (
        (r"twice|duplicate|repeat|again|same (event|message|request)|idempot", "The calendar sends the same event twice now and then. Never take a deposit twice for one booking."),
        (r"error|fail|down|slow|outage|unavailable|timeout|wrong with|system", "The calendar is slow on Monday mornings and may answer 503. Wait and try again, and never book blind."),
        (r"schedul|night|daily|job|cron|automatic|remind|event", "Every evening at 18:00 a schedule.reminders event comes. Write to every band that plays the next day, once."),
        (r"invoice|receipt|tax|monthly|account|regular|standing", "Bands with a monthly account pay no deposit. Their bookings go on the invoice."),
        (r"test|live|production|real money|card", "Test cards only for now."))),
)

SCENARIO = Scenario(
    name="marrow-lane", client_name="Marrow Lane Rehearsal Rooms", request_text=REQUEST, people=PEOPLE,
    starts_at=datetime(2026, 12, 14, 9, tzinfo=timezone(timedelta(hours=-5))), orders=(), cases=(), returns_days_ago={}, practice=Seed([], [], {}),
    deadline_s=120, description="An invented client, for discovery only.")
