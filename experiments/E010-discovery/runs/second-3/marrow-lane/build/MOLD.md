# Marrow Lane Rehearsal Rooms: the mold, version 1

Handle incoming rehearsal room booking messages for Marrow Lane Rehearsal Rooms—booking, moving, and cancelling hourly room reservations, taking and returning deposits, sending reminders, and replying to bands—while routing unusual or high-risk cases to the front desk.

20 statements: 17 said by the client, 3 our own defaults.

## What the app does

- **M1** Read incoming rehearsal room booking messages from bands, book, move, or cancel hourly room reservations in the building, take or return the deposit, and write back to the band.
  - Marrow Lane Rehearsal Rooms, in the request: “We rent rehearsal rooms to bands, by the hour, in one building.”
  - Marrow Lane Rehearsal Rooms, in the request: “Around 250 booking messages a week come in and my two front-desk people cannot keep up.”
  - Marrow Lane Rehearsal Rooms, in the request: “We want software that reads each message, books, moves or cancels, takes or returns the deposit, and writes back.”
- **M13** If a booking request is missing the date, the hours, or the band's name, reply asking for the missing information and do not hold any room.
  - Marco Silva, front desk lead, answer 13.3: “If the date, the hours or the band's name is missing, ask for it and hold nothing.”

## Rules

- **M4 (P1)** If a band cancels 48 hours or more before the session start (with exactly 48 hours included), refund the entire deposit. If a band cancels less than 48 hours before the session start, keep the deposit.
  - Marco Silva, front desk lead, answer 4.1: “P1: cancel 48 hours or more before the start and the whole deposit goes back.”
  - Marco Silva, front desk lead, answer 4.2: “Later than that, we keep it.”
  - Marco Silva, front desk lead, answer 4.3: “Exactly 48 hours is early enough.”
- **M5 (P2)** A booking can be moved once for free up to 24 hours before the session start. A second move counts as a cancellation and follows the cancellation rules (P1).
  - Marco Silva, front desk lead, answer 4.4: “P2: a booking can be moved once for free, up to 24 hours before.”
  - Marco Silva, front desk lead, answer 4.5: “The second move counts as a cancellation.”
- **M6 (P3)** The deposit is 30% of the room price, rounded up to the next whole dollar, and is taken when the booking is confirmed.
  - Marco Silva, front desk lead, answer 7.4: “P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm.”
- **M7 (P4)** If a band is 20 minutes late without a word, it is a no-show: the room is released and the deposit is kept.
  - Marco Silva, front desk lead, answer 4.6: “P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept.”
- **M8 (P5)** Bookings for under-18s must include an adult's name and phone number on the booking.
  - Marco Silva, front desk lead, answer 4.7: “P5: under-18s need an adult's name and phone number on the booking.”
- **M9 (P6)** The drum room closes at 21:00 and all rooms close at 23:00. No bookings involving drums are allowed on Sundays.
  - Marco Silva, front desk lead, answer 4.8: “P6: the drum room closes at 21:00, and all rooms close at 23:00.”
  - Marco Silva, front desk lead, answer 4.9: “On Sundays nothing with drums is booked.”
- **M12 (P9)** A band that still owes money cannot book a room until the unpaid balance has been paid.
  - Lena Fox, owner, answer 10.1: “P9: a band that still owes us money cannot book until it has paid.”
- **M18** If an under-18 booking request is missing an adult's name or phone number, ask for the missing details and do not hold the room until they are provided.
  - **Our default. Nobody said this.**
  - Why: Nobody specified what to do when an under-18 booking arrives without an adult's name and phone number; asking without holding a room avoids blocking availability or confirming an invalid booking.

## What needs a person's approval

- **M10 (P7)** Refunding more than $120 in a single transaction requires Lena's approval first via teamchat_request_approval. Refunds of $120 or less (with exactly $120 included) do not require approval.
  - Lena Fox, owner, answer 30.1: “P7: giving back more than $120 in one go needs my yes first.”
  - Lena Fox, owner, answer 30.2: “$120 is fine without me.”

## What goes to a person

- **M2** Route any unusual booking message to the front desk instead of handling it automatically.
  - Marrow Lane Rehearsal Rooms, in the request: “Anything unusual should come to us.”
- **M11 (P8)** Any message mentioning damage to gear, an injury, or a lawyer must be handed over to the front desk. The app must only reply to confirm that we received the message.
  - Lena Fox, owner, answer 27.1: “P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk.”
  - Lena Fox, owner, answer 27.2: “The app only says that we got the message.”

## How the app writes

- **M14** Write to bands in a friendly, short tone, always include the room, the day, and the hours, and sign every message "The Marrow Lane desk".
  - Marco Silva, front desk lead, answer 17.5: “We write like friends, short, always with the room, the day and the hours, and sign "The Marrow Lane desk".”
- **M19** While waiting for Lena's approval on a refund over $120, do not issue the refund; reply to the band that their request is being reviewed without promising the refund, and leave the ticket open until approval is decided.
  - **Our default. Nobody said this.**
  - Why: Nobody specified what to tell the band while waiting for Lena to approve a refund over $120; acknowledging receipt without promising the refund avoids making an unauthorized commitment.

## Systems and events

- **M15** The calendar service is slow on Monday mornings and may return 503 errors; wait and retry when this happens, and never confirm or create a booking without verifying availability on the calendar.
  - Iris Wu, keeps the books and the systems, answer 3.1: “The calendar is slow on Monday mornings and may answer 503.”
  - Iris Wu, keeps the books and the systems, answer 3.2: “Wait and try again, and never book blind.”
- **M16** When the schedule.reminders event arrives every evening at 18:00, send one reminder message to every band that is scheduled to play the next day.
  - Iris Wu, keeps the books and the systems, answer 19.1: “Every evening at 18:00 a schedule.reminders event comes.”
  - Iris Wu, keeps the books and the systems, answer 19.2: “Write to every band that plays the next day, once.”
- **M17** The calendar occasionally sends duplicate events; handle duplicate events idempotently and never take a deposit twice for the same booking.
  - Iris Wu, keeps the books and the systems, answer 49.1: “The calendar sends the same event twice now and then.”
  - Iris Wu, keeps the books and the systems, answer 49.2: “Never take a deposit twice for one booking.”
- **M20** If the payments or helpdesk service fails mid-booking, do not confirm the booking or promise a room; hand the ticket over to the front desk with an internal note.
  - **Our default. Nobody said this.**
  - Why: Nobody specified how to handle payment or helpdesk failures mid-booking; handing over without confirming prevents double bookings and lost deposits.

## How success is measured

- **M3** Success is measured by handling eight in ten incoming booking messages without the front desk, with no double bookings ever so that nobody turns up to a room that is already taken.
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
