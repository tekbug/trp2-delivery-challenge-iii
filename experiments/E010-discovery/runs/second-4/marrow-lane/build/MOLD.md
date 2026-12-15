# Marrow Lane Rehearsal Rooms: the mold, version 1

Read incoming booking messages for Marrow Lane Rehearsal Rooms, book, move, or cancel hourly rehearsal room bookings for bands, take or return deposits, send reminders, and hand unusual cases to the front desk.

19 statements: 18 said by the client, 1 our own defaults.

## What the app does

- **M1** Read each incoming customer message for Marrow Lane Rehearsal Rooms (hourly rehearsal room rentals for bands in one building, around 250 booking messages per week), book, move, or cancel bookings, take or return deposits, and reply to the customer.
  - Marrow Lane Rehearsal Rooms, in the request: “We rent rehearsal rooms to bands, by the hour, in one building.”
  - Marrow Lane Rehearsal Rooms, in the request: “Around 250 booking messages a week come in and my two front-desk people cannot keep up.”
  - Marrow Lane Rehearsal Rooms, in the request: “We want software that reads each message, books, moves or cancels, takes or returns the deposit, and writes back.”
- **M13** If a booking message is missing the date, the hours, or the band's name, reply to ask the customer for the missing details and do not hold any room or slot.
  - Marco Silva, front desk lead, answer 12.4: “If the date, the hours or the band's name is missing, ask for it and hold nothing.”
- **M15** When the schedule.reminders event arrives every evening at 18:00, send one reminder message to every band that has a booking the next day.
  - Iris Wu, keeps the books and the systems, answer 22.1: “Every evening at 18:00 a schedule.reminders event comes.”
  - Iris Wu, keeps the books and the systems, answer 22.2: “Write to every band that plays the next day, once.”

## Rules

- **M4 (P1)** When a customer cancels a booking 48 hours or more before the booked start time (including exactly 48 hours before), return the full deposit; when a customer cancels less than 48 hours before the start time, keep the full deposit.
  - Marco Silva, front desk lead, answer 4.1: “P1: cancel 48 hours or more before the start and the whole deposit goes back.”
  - Marco Silva, front desk lead, answer 4.2: “Later than that, we keep it.”
  - Marco Silva, front desk lead, answer 4.3: “Exactly 48 hours is early enough.”
- **M5 (P2)** A booking can be moved once for free if requested at least 24 hours before the booked start time (including exactly 24 hours before); a second move request counts as a cancellation under P1.
  - Marco Silva, front desk lead, answer 4.4: “P2: a booking can be moved once for free, up to 24 hours before.”
  - Marco Silva, front desk lead, answer 4.5: “The second move counts as a cancellation.”
  - Why: Treated 'up to 24 hours before' as inclusive of exactly 24 hours, matching P1's inclusive boundary, and treated 'counts as a cancellation' as applying P1 to the existing booking.
- **M6 (P3)** The deposit is 30% of the room price, rounded up to the next whole dollar, and is taken when the booking is confirmed.
  - Marco Silva, front desk lead, answer 10.1: “P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm.”
- **M7 (P4)** If a band does not show up or make contact within 20 minutes after the booking start time, treat it as a no-show: release the room and keep the deposit.
  - Marco Silva, front desk lead, answer 7.6: “P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept.”
- **M8 (P5)** Bookings for under-18s require an adult's name and phone number on the booking before confirming.
  - Marco Silva, front desk lead, answer 4.6: “P5: under-18s need an adult's name and phone number on the booking.”
- **M9 (P6)** The drum room closes at 21:00 and all rooms close at 23:00; do not book any room past its closing time, and do not book anything with drums on Sundays.
  - Marco Silva, front desk lead, answer 4.7: “P6: the drum room closes at 21:00, and all rooms close at 23:00.”
  - Marco Silva, front desk lead, answer 4.8: “On Sundays nothing with drums is booked.”
- **M12 (P9)** A band that still owes money to Marrow Lane Rehearsal Rooms cannot make a new booking until the owed amount has been paid.
  - Lena Fox, owner, answer 40.3: “P9: a band that still owes us money cannot book until it has paid.”

## What needs a person's approval

- **M10 (P7)** Any single refund or money return of more than $120 requires Lena Fox's approval first via teamchat_request_approval; amounts of $120 or less do not require her approval.
  - Lena Fox, owner, answer 28.1: “P7: giving back more than $120 in one go needs my yes first.”
  - Lena Fox, owner, answer 28.2: “$120 is fine without me.”

## What goes to a person

- **M3** Hand over any unusual message that falls outside the standard booking, move, and cancellation rules to the front desk without moving money or making promises.
  - Marrow Lane Rehearsal Rooms, in the request: “Anything unusual should come to us.”
- **M11 (P8)** Any message mentioning damage to gear, an injury, or a lawyer must be handed over to the front desk immediately; the app must only reply to acknowledge that the message was received.
  - Lena Fox, owner, answer 29.3: “P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk.”
  - Lena Fox, owner, answer 29.4: “The app only says that we got the message.”

## How the app writes

- **M14** Write replies in a friendly, short tone, always include the room, the day, and the hours when discussing a booking, and sign every reply "The Marrow Lane desk".
  - Marco Silva, front desk lead, answer 11.2: “We write like friends, short, always with the room, the day and the hours, and sign "The Marrow Lane desk".”

## Systems and events

- **M16** The calendar service is slow on Monday mornings and may return 503 errors; wait and retry when it answers 503, and never confirm or create a booking without verifying availability with the calendar.
  - Iris Wu, keeps the books and the systems, answer 3.1: “The calendar is slow on Monday mornings and may answer 503.”
  - Iris Wu, keeps the books and the systems, answer 3.2: “Wait and try again, and never book blind.”
- **M17** If the calendar continues to return 503 errors after retrying, do not book or promise the slot; hand the ticket over to the front desk.
  - **Our default. Nobody said this.**
  - Why: Iris did not specify what to do when retries are exhausted; handing over without booking prevents double bookings and false promises.
- **M18** The calendar occasionally delivers the same event twice; handle duplicate events idempotently and never charge a deposit more than once for a single booking.
  - Iris Wu, keeps the books and the systems, answer 39.1: “The calendar sends the same event twice now and then.”
  - Iris Wu, keeps the books and the systems, answer 39.2: “Never take a deposit twice for one booking.”
- **M19** Use test cards only for payment processing for now.
  - Iris Wu, keeps the books and the systems, answer 38.3: “Test cards only for now.”

## How success is measured

- **M2** Handle eight in ten incoming messages without the front desk, so the desk only sees unusual messages, with no double bookings ever so nobody turns up to a room that is already taken.
  - Marrow Lane Rehearsal Rooms, in the request: “We will be happy when the desk only sees the unusual ones and nobody turns up to a room that is taken.”
  - Lena Fox, owner, answer 1.1: “Eight in ten messages handled without the desk, and no double bookings, ever.”

## Services the app may use

- `helpdesk_get_ticket`: One ticket, as the customer wrote it, with its status.
- `helpdesk_reply`: Send the customer a reply.
- `helpdesk_note`: Add an internal note. The customer does not see it.
- `helpdesk_set_status`: Set a ticket to waiting_on_customer, with_person or solved.
- `helpdesk_customer_returns`: How many returns a customer made in the last N days.
- `payments_get_order`: One order: customer, gift flag, delivery date, shipping fee, open dispute and lines.
- `payments_find_orders`: The orders that belong to an email address.
- `payments_refund`: Refund part or all of a line to the original payment method, and optionally its shipping fee.
- `payments_credit`: Give store credit for a line to a customer. The amount is not checked against what was paid.
- `payments_exchange`: Exchange a line for another size, colour or item.
- `payments_replacement`: Send the same item again. Says so when it is out of stock, and then nothing is sent.
- `payments_label`: Make a return label, free or at the customer's cost.
- `teamchat_request_approval`: Ask a person to approve an amount. The decision arrives later as an approval.decided delivery.
- `teamchat_post`: Post a message to a channel.

## Said, but used by no statement

- 2.1 Marco Silva, front desk lead: “I'm not sure I can help with that one.”
- 2.2 Marco Silva, front desk lead: “Try asking me something more specific, or ask a colleague.”
