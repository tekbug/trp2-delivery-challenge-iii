# Marrow Lane Rehearsal Rooms: the mold, version 1

This app handles incoming rehearsal room booking messages for Marrow Lane Rehearsal Rooms, allowing bands to book, move, or cancel hourly room rentals and manage deposits automatically so the front desk only handles unusual cases.

18 statements: 14 said by the client, 4 our own defaults.

## What the app does

- **M1** The app reads each incoming booking message for hourly rehearsal room rentals in the building, handles booking, moving, or cancelling a room, takes or returns the deposit as applicable, and writes back to the customer.
  - Marrow Lane Rehearsal Rooms, in the request: “We rent rehearsal rooms to bands, by the hour, in one building.”
  - Marrow Lane Rehearsal Rooms, in the request: “Around 250 booking messages a week come in and my two front-desk people cannot keep up.”
  - Marrow Lane Rehearsal Rooms, in the request: “We want software that reads each message, books, moves or cancels, takes or returns the deposit, and writes back.”

## Rules

- **M2 (P1)** When a customer cancels a booking 48 hours or more before the scheduled start time (including at exactly 48 hours before the start), the full deposit is returned. If the cancellation is made less than 48 hours before the scheduled start time, the deposit is kept.
  - Marco Silva, front desk lead, answer 2.1: “P1: cancel 48 hours or more before the start and the whole deposit goes back.”
  - Marco Silva, front desk lead, answer 2.2: “Later than that, we keep it.”
  - Marco Silva, front desk lead, answer 2.3: “Exactly 48 hours is early enough.”
- **M3 (P3)** The deposit is 30% of the room price, rounded up to the next whole dollar, and is taken when the booking is confirmed.
  - Marco Silva, front desk lead, answer 2.4: “P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm.”
- **M4 (P4)** If a band does not arrive and has not made contact after 20 minutes past the scheduled start time, it is treated as a no-show: the room is released and the deposit is kept.
  - Marco Silva, front desk lead, answer 8.1: “P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept.”
- **M5 (P5)** Bookings for under-18s require an adult's name and phone number on the booking before it can be confirmed.
  - Marco Silva, front desk lead, answer 2.5: “P5: under-18s need an adult's name and phone number on the booking.”
- **M6 (P6)** The drum room closes at 21:00, and all rooms close at 23:00; no bookings may extend past these closing times. On Sundays, nothing with drums may be booked.
  - Marco Silva, front desk lead, answer 2.6: “P6: the drum room closes at 21:00, and all rooms close at 23:00.”
  - Marco Silva, front desk lead, answer 2.7: “On Sundays nothing with drums is booked.”
- **M12 (P2)** A booking can be moved once for free, up to 24 hours before the scheduled start time (including at 24 hours before). A second move counts as a cancellation.
  - Marco Silva, front desk lead, answer 12.1: “P2: a booking can be moved once for free, up to 24 hours before.”
  - Marco Silva, front desk lead, answer 12.2: “The second move counts as a cancellation.”

## What needs a person's approval

- **M7 (P7)** Returning more than $120 in a single refund requires approval from Lena Fox (owner) before the money is returned. Refunds of $120 or less do not require approval.
  - Lena Fox, owner, answer 9.1: “P7: giving back more than $120 in one go needs my yes first.”
  - Lena Fox, owner, answer 9.2: “$120 is fine without me.”

## What goes to a person

- **M8 (P8)** Any message mentioning damage to gear, an injury, or a lawyer must be handed over to the front desk without taking any other action.
  - Lena Fox, owner, answer 1.2: “P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk.”
- **M10** Any unusual request that falls outside the standard booking, moving, and cancellation rules is handed over to the front desk.
  - Marrow Lane Rehearsal Rooms, in the request: “Anything unusual should come to us.”
- **M13** If a booking request asks for a start time, duration, or advance notice whose rules are not defined (such as opening hours or minimum/maximum hours), hand it over to the front desk rather than confirming.
  - **Our default. Nobody said this.**
  - Why: Closing times were given, but opening hours, minimum/maximum booking lengths, and advance-booking limits were not specified; handing over prevents invalid bookings.

## How the app writes

- **M9 (P8)** When handing over a message under P8 (damage to gear, an injury, or mention of a lawyer), the app replies only to confirm that the message was received.
  - Lena Fox, owner, answer 1.2: “P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk.”
  - Lena Fox, owner, answer 1.3: “The app only says that we got the message.”
- **M14** If a booking request is missing required details (such as date, time, room, or an adult's name and phone number for under-18s), ask the customer for the missing information and set the ticket to waiting_on_customer without confirming the booking or taking a deposit.
  - **Our default. Nobody said this.**
  - Why: Nobody specified how to handle incomplete requests; asking the customer and holding off on confirmation or payment avoids double bookings and premature charges.
- **M17** Replies to customers should be friendly and short, always include the room, the day, and the hours, and be signed "The Marrow Lane desk".
  - Marco Silva, front desk lead, answer 14.2: “We write like friends, short, always with the room, the day and the hours, and sign "The Marrow Lane desk".”

## Systems and events

- **M15** If an approval request under P7 is rejected, do not issue the refund and hand the ticket over to the front desk with an internal note.
  - **Our default. Nobody said this.**
  - Why: The client did not state what to do if Lena rejects a refund over $120; leaving the money unmoved and handing over to the front desk does the least harm.
- **M16** If a required external service fails or cannot verify room availability or process a deposit or refund, do not confirm the booking or promise a refund; add an internal note explaining the error and hand the ticket over to the front desk.
  - **Our default. Nobody said this.**
  - Why: No error-handling behavior was specified; handing over without confirming or moving money prevents double bookings and financial errors.
- **M18** The calendar service is slow on Monday mornings and may return a 503 error; when this happens, wait and try again, and never book blind without verifying availability.
  - Iris Wu, keeps the books and the systems, answer 16.1: “The calendar is slow on Monday mornings and may answer 503.”
  - Iris Wu, keeps the books and the systems, answer 16.2: “Wait and try again, and never book blind.”

## How success is measured

- **M11** Success is measured by handling eight in ten incoming messages without front-desk involvement, ensuring the front desk only sees unusual requests, and having zero double bookings.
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

- 4.1 Lena Fox, owner: “I'm not sure I can help with that one.”
- 4.2 Lena Fox, owner: “Try asking me something more specific, or ask a colleague.”
