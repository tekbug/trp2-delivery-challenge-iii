# Marrow Lane Rehearsal Rooms: the mold, version 1

An automated booking assistant for Marrow Lane Rehearsal Rooms that reads incoming band booking messages, handles bookings, moves, cancellations, and deposits, and replies to customers, while handing unusual cases to the front desk.

20 statements: 16 said by the client, 4 our own defaults.

## What the app does

- **M1** Read each incoming booking message for Marrow Lane Rehearsal Rooms (which rents rehearsal rooms to bands by the hour in one building), book, move, or cancel rooms, take or return the deposit, and write back to the customer.
  - Marrow Lane Rehearsal Rooms, in the request: “We rent rehearsal rooms to bands, by the hour, in one building.”
  - Marrow Lane Rehearsal Rooms, in the request: “Around 250 booking messages a week come in and my two front-desk people cannot keep up.”
  - Marrow Lane Rehearsal Rooms, in the request: “We want software that reads each message, books, moves or cancels, takes or returns the deposit, and writes back.”

## Rules

- **M4 (P1)** If a booking is cancelled 48 hours or more before its booked start time, including exactly 48 hours before, return the whole deposit; if cancelled later than 48 hours before the start, keep the deposit.
  - Marco Silva, front desk lead, answer 1.1: “P1: cancel 48 hours or more before the start and the whole deposit goes back.”
  - Marco Silva, front desk lead, answer 1.2: “Later than that, we keep it.”
  - Marco Silva, front desk lead, answer 1.3: “Exactly 48 hours is early enough.”
- **M5 (P2)** A booking can be moved once for free up to 24 hours before the booked start time; a second move counts as a cancellation.
  - Marco Silva, front desk lead, answer 1.4: “P2: a booking can be moved once for free, up to 24 hours before.”
  - Marco Silva, front desk lead, answer 1.5: “The second move counts as a cancellation.”
- **M6 (P3)** The deposit is 30% of the room price, rounded up to the next whole dollar, and is taken when the booking is confirmed.
  - Marco Silva, front desk lead, answer 4.6: “P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm.”
- **M7 (P4)** If 20 minutes pass after the booked start time without a word from the band, treat it as a no-show: release the room and keep the deposit.
  - Marco Silva, front desk lead, answer 4.7: “P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept.”
- **M8 (P5)** Bookings for under-18s must include an adult's name and phone number on the booking.
  - Marco Silva, front desk lead, answer 1.6: “P5: under-18s need an adult's name and phone number on the booking.”
- **M9 (P6)** The drum room closes at 21:00, all rooms close at 23:00, and on Sundays nothing with drums may be booked.
  - Marco Silva, front desk lead, answer 2.2: “P6: the drum room closes at 21:00, and all rooms close at 23:00.”
  - Marco Silva, front desk lead, answer 2.3: “On Sundays nothing with drums is booked.”
- **M10** If the date, the hours, or the band's name is missing from a booking request, ask the customer for the missing details and do not hold any room.
  - Marco Silva, front desk lead, answer 2.4: “If the date, the hours or the band's name is missing, ask for it and hold nothing.”
- **M14 (P9)** A band that still owes money cannot book a room until it has paid.
  - Lena Fox, owner, answer 20.1: “P9: a band that still owes us money cannot book until it has paid.”
- **M18** When an under-18 booking request does not include an adult's name and phone number, ask the customer for those details and hold nothing.
  - **Our default. Nobody said this.**
  - Why: Matches the rule for missing booking details (2.4) without refusing outright or holding an unconfirmed room.
- **M19** Return qualifying deposits to the original payment method, and when a refund exceeds $120, wait for Lena Fox's approval before issuing the refund or promising it to the customer.
  - **Our default. Nobody said this.**
  - Why: Safest default: does not move money or make promises before required approval, and returns deposits to the original payment method rather than issuing store credit.

## What needs a person's approval

- **M12 (P7)** Returning more than $120 in one go requires Lena Fox's (lena) approval first; returning $120 or less does not require her approval.
  - Lena Fox, owner, answer 18.1: “P7: giving back more than $120 in one go needs my yes first.”
  - Lena Fox, owner, answer 18.2: “$120 is fine without me.”

## What goes to a person

- **M2** Hand over any unusual booking or message to the front desk instead of handling it automatically.
  - Marrow Lane Rehearsal Rooms, in the request: “Anything unusual should come to us.”
- **M13 (P8)** Any message mentioning damage to gear, an injury, or a lawyer must go to the front desk; the app only replies to say that the message was received.
  - Lena Fox, owner, answer 23.1: “P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk.”
  - Lena Fox, owner, answer 23.2: “The app only says that we got the message.”
- **M17** Until the list of rooms and their exact hourly rates are provided, hand over booking requests that require calculating a room price and 30% deposit to the front desk rather than guessing prices or charging money.
  - **Our default. Nobody said this.**
  - Why: Nobody provided the room names or hourly rates needed to calculate the 30% deposit; handing over avoids quoting wrong prices or taking incorrect deposits.
- **M20** If the app cannot verify whether a band owes money under P9, or if the payments or helpdesk system fails unexpectedly, do not move money or promise a booking; hand the ticket over to the front desk.
  - **Our default. Nobody said this.**
  - Why: Nobody specified where the unpaid-balance list lives or how to handle non-calendar outages; handing over avoids booking a band that owes money or acting blind.

## How the app writes

- **M11** Write to customers in a friendly, short tone, always include the room, the day, and the hours, and sign off as "The Marrow Lane desk".
  - Marco Silva, front desk lead, answer 2.5: “We write like friends, short, always with the room, the day and the hours, and sign "The Marrow Lane desk".”

## Systems and events

- **M15** The calendar may be slow on Monday mornings and return 503; wait and try again, and never book a room without confirming availability.
  - Iris Wu, keeps the books and the systems, answer 8.1: “The calendar is slow on Monday mornings and may answer 503.”
  - Iris Wu, keeps the books and the systems, answer 8.2: “Wait and try again, and never book blind.”
- **M16** Use test cards only for payment processing for now.
  - Iris Wu, keeps the books and the systems, answer 8.3: “Test cards only for now.”

## How success is measured

- **M3** The front desk only sees unusual messages, and no band turns up to a room that is already taken.
  - Marrow Lane Rehearsal Rooms, in the request: “We will be happy when the desk only sees the unusual ones and nobody turns up to a room that is taken.”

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

- 7.1 Iris Wu, keeps the books and the systems: “I'm not sure I can help with that one.”
- 7.2 Iris Wu, keeps the books and the systems: “Try asking me something more specific, or ask a colleague.”
