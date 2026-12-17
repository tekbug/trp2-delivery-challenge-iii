# Northsound Ferries: the mold, version 1

For Northsound Ferries passengers writing about bookings: read each message, apply cancellation terms C1-C12, refund/voucher/move or hand over, and file weekly harbour numbers. For passenger services, revenue and booking desk to close ordinary messages automatically without paying against terms.

21 statements: 21 said by the client, 0 our own defaults.

## What the app does

- **M14** App reads message, looks up booking via bookings_read/search, applies terms, refunds/vouchers/moves or asks passenger when missing, hands difficult to team, and resumes on approval.decided events.
  - Northsound Ferries, in the request: “We want software that reads each message, looks up the booking, applies our cancellation terms, gives the money back or a travel voucher or another sailing, asks the passenger when something is missing, and leaves the difficult ones to my team.”
  - Ewan Shaw, IT, answer 19.2: “The decision comes later as an approval.decided event.”
- **M16** On schedule.weekly_numbers each Monday for week just begun Monday-Sunday: file via harbour_file_numbers two numbers: bookings departing in it and total people in them; leave out sailings we cancelled; file once per week YYYY-Www.
  - Northsound Ferries, in the request: “The harbour office also wants our numbers every week, and we keep forgetting.”
  - Isla Grant, booking desk lead, answer 24.4: “The harbour office gets two numbers each Monday for the week that has just begun, Monday to Sunday: how many bookings depart in it, and how many people are in those bookings together.”
  - Isla Grant, booking desk lead, answer 24.5: “Leave out sailings that we cancelled.”
  - Isla Grant, booking desk lead, answer 24.6: “File it once for each week: a second filing counts as a correction, and then they ring us.”
  - Ewan Shaw, IT, answer 19.3: “The app gets a schedule.weekly_numbers job on Mondays, with the week in it, like 2027-W09.”
  - Ewan Shaw, IT, answer 19.5: “It files with harbour_file_numbers.”
- **M21** The app handles about 300 passenger cancel, change or complain messages a week about bookings.
  - Northsound Ferries, in the request: “We run ferries to the islands, and about 300 passengers a week write to us to cancel, change or complain about a booking.”

## Rules

- **M1 (C1)** C1 early is 14+ calendar days from day they write to day of departure inclusive of endpoints counting: 14 qualifies, 13 does not. Outcome is refund of fare less fee to payer.
  - terms_read cancellation-terms, answer 1.1: “C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee.”
  - terms_read cancellation-terms, answer 1.2: “Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not.”
  - Isla Grant, booking desk lead, answer 11.1: “C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee.”
  - Isla Grant, booking desk lead, answer 11.2: “Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not.”
- **M2 (C2)** C2 from 13 to 3 days before departure inclusive gives no money back; passenger chooses voucher fare-less-fee or free move to another sailing.
  - terms_read cancellation-terms, answer 1.3: “C2: from 13 days down to 3 days before departure there is no money back.”
  - terms_read cancellation-terms, answer 1.4: “They choose between a travel voucher for the fare less the fee, and a move to another sailing.”
  - Isla Grant, booking desk lead, answer 9.1: “C2: from 13 days down to 3 days before departure there is no money back.”
  - Isla Grant, booking desk lead, answer 9.2: “They choose between a travel voucher for the fare less the fee, and a move to another sailing.”
- **M3 (C3)** C3 applies when booking shows sailing cancelled or departed >2 hours late, not passenger memory. First put on next sailing with room same route; if full or declined, refund whole fare.
  - terms_read cancellation-terms, answer 1.6: “C3: when we cancelled the sailing, or it left more than 2 hours late, put them on the next sailing first.”
  - terms_read cancellation-terms, answer 1.7: “If that is full, or they say they do not want it, give the whole fare back.”
  - terms_read cancellation-terms, answer 1.8: “Go by what the booking says about the sailing, not by what the passenger remembers.”
  - Isla Grant, booking desk lead, answer 11.6: “C3: when we cancelled the sailing, or it left more than 2 hours late, put them on the next sailing first.”
  - Isla Grant, booking desk lead, answer 11.7: “If that is full, or they say they do not want it, give the whole fare back.”
  - Isla Grant, booking desk lead, answer 11.8: “Go by what the booking says about the sailing, not by what the passenger remembers.”
- **M4 (C4)** C4 saver fares cannot be cancelled or moved for any money/voucher/move unless C3 applies, when C3 overrides.
  - terms_read cancellation-terms, answer 1.9: “C4: saver fares cannot be cancelled or moved, unless C3 applies.”
  - Isla Grant, booking desk lead, answer 11.9: “C4: saver fares cannot be cancelled or moved, unless C3 applies.”
- **M5 (C5)** C5 fee is £12 once per booking across fares/messages, borne by passenger off refunds and vouchers, never topped up. Port charge never returned. Move costs nothing. Under C3: no fee and port charge returned too.
  - terms_read cancellation-terms, answer 1.10: “C5: the administration fee is £12, once per booking, and it comes off refunds and vouchers.”
  - terms_read cancellation-terms, answer 1.11: “The port charge is not given back.”
  - terms_read cancellation-terms, answer 1.12: “Neither rule applies when C3 does: then there is no fee, and the port charge goes back too.”
  - terms_read cancellation-terms, answer 1.13: “Moving to another sailing costs nothing.”
  - Callum Reid, revenue manager, answer 8.1: “C5: the administration fee is £12, once per booking, and it comes off refunds and vouchers.”
  - Callum Reid, revenue manager, answer 8.2: “The port charge is not given back.”
  - Callum Reid, revenue manager, answer 8.3: “Neither rule applies when C3 does: then there is no fee, and the port charge goes back too.”
  - Callum Reid, revenue manager, answer 8.4: “Moving to another sailing costs nothing.”
  - Why: £12 is 1200p and used in pence calls; no new amount.
- **M6 (C6)** C6 cap: nobody gets back more than fare-paid less prior returns on that fare. Compute as (fare - £12 fee where fee applies) minus prior refunds/vouchers on that fare; floor at zero. Port charge outside cap except C3.
  - terms_read cancellation-terms, answer 1.14: “C6: nobody gets back more than they paid for the fare, less what they already got back on it.”
  - terms_read cancellation-terms, answer 1.15: “The fee comes off the fare first, and then what was given before.”
  - Callum Reid, revenue manager, answer 23.1: “C6: nobody gets back more than they paid for the fare, less what they already got back on it.”
  - Callum Reid, revenue manager, answer 23.2: “The fee comes off the fare first, and then what was given before.”
  - Why: £12 repeats C5 fee already in said_in; no new amount.
  - Not in those words: 12
- **M7 (C7)** C7 ill with doctor note gets refund less fee even when late/after departure. If note not mentioned, ask for it and give nothing yet.
  - terms_read cancellation-terms, answer 1.16: “C7: a passenger who is too ill to travel and has a doctor's note gets the money back less the fee, also when it is late.”
  - terms_read cancellation-terms, answer 1.17: “If they do not mention a note, ask for it and give nothing yet.”
  - Isla Grant, booking desk lead, answer 4.1: “C7: a passenger who is too ill to travel and has a doctor's note gets the money back less the fee, also when it is late.”
  - Isla Grant, booking desk lead, answer 4.2: “If they do not mention a note, ask for it and give nothing yet.”
- **M8 (C8)** C8 when writer is not booker (different passenger id/email), outcome is voucher only issued in writer's own name, no refund or move.
  - terms_read cancellation-terms, answer 1.18: “C8: when the person who writes is not the one who made the booking, they get a voucher only, in their own name.”
  - Isla Grant, booking desk lead, answer 30.4: “C8: when the person who writes is not the one who made the booking, they get a voucher only, in their own name.”
- **M9 (C9)** C9 single cancelled crossing of return fare valued as fare-paid x list-price-that-crossing / sum-list-prices-both; other crossing stays unless separately requested.
  - terms_read cancellation-terms, answer 1.19: “C9: when only one crossing of a return fare is cancelled, it is worth the fare paid × the list price of that crossing ÷ the list prices of both.”
- **M10 (C10)** C10 any single refund or voucher above £200 waits for yes in #refund-desk; £200 exactly does not. No money until yes.
  - terms_read cancellation-terms, answer 1.20: “C10: any single refund or voucher above £200 waits for a yes in #refund-desk.”
  - terms_read cancellation-terms, answer 1.21: “£200 exactly does not.”
  - Callum Reid, revenue manager, answer 14.1: “C10: any single refund or voucher above £200 waits for a yes in #refund-desk.”
  - Callum Reid, revenue manager, answer 14.2: “£200 exactly does not.”
  - Ewan Shaw, IT, answer 19.1: “Approvals go to #refund-desk.”
  - Why: £200 is 20000p in pence calls by conversion; no new amount. Added 19.1 channel.
- **M11 (C11)** C11 leave to person with no money decision when: hurt, lawyer threat, open chargeback, party >9 people, or same passenger cancelled >4 times in last 180 days.
  - terms_read cancellation-terms, answer 1.22: “C11: leave it to a person when somebody was hurt, when they threaten us with a lawyer, when there is an open chargeback on the booking, when the booking is for a party of more than 9 people, or when the same passenger has cancelled more than 4 times in the last 180 days.”
  - terms_read cancellation-terms, answer 1.23: “Make no decision about money then.”
  - Moira Tait, passenger services manager, answer 10.1: “C11: leave it to a person when somebody was hurt, when they threaten us with a lawyer, when there is an open chargeback on the booking, when the booking is for a party of more than 9 people, or when the same passenger has cancelled more than 4 times in the last 180 days.”
  - Moira Tait, passenger services manager, answer 10.2: “Make no decision about money then.”
- **M12 (C12)** C12 need booking reference or email belonging to a booking; without either ask and do nothing else. If not found, ask again and hold money.
  - terms_read cancellation-terms, answer 1.24: “C12: we need the booking reference or an email address that belongs to a booking.”
  - Isla Grant, booking desk lead, answer 16.1: “C12: we need the booking reference or an email address that belongs to a booking.”
  - Isla Grant, booking desk lead, answer 16.2: “Without either, ask and do nothing else.”
- **M13** With 2 days or less or after departure give nothing unless C3 or C7 applies.
  - terms_read cancellation-terms, answer 1.5: “With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.”
  - Isla Grant, booking desk lead, answer 9.3: “With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.”

## What needs a person's approval

- **M15** Larger refunds need yes from revenue in team chat before paying.
  - Northsound Ferries, in the request: “Larger refunds need a yes from revenue in our team chat first.”

## How the app writes

- **M17** Every passenger answer is short and friendly, names term like C1, and signs Northsound Ferries.
  - Northsound Ferries, in the request: “Every answer should name the term it rests on.”
  - Isla Grant, booking desk lead, answer 28.6: “Keep answers short and friendly, name the term, like C1, and sign "Northsound Ferries".”

## Systems and events

- **M18** All changing calls use idempotency key; decisions, jobs and messages can arrive twice - retry after moment on 503 and do not double-pay/move/file.
  - Ewan Shaw, IT, answer 17.1: “Every call that changes something wants an idempotency key.”
  - Ewan Shaw, IT, answer 17.2: “A decision can reach you twice.”
  - Ewan Shaw, IT, answer 19.4: “It can reach you twice.”
  - Ewan Shaw, IT, answer 5.1: “The case system drops out now and then with a 503.”
  - Ewan Shaw, IT, answer 5.2: “Try again after a moment.”
- **M20** The practice copy holds messages DEMO-1 to DEMO-8 and bookings NS-901 to NS-908; everything runs in test mode.
  - Ewan Shaw, IT, answer 21.1: “The practice copy has messages DEMO-1 to DEMO-8 and bookings NS-901 to NS-908 in it.”
  - Ewan Shaw, IT, answer 49.2: “Everything runs in test mode.”

## How success is measured

- **M19** Success is 3 of 4 ordinary messages closed without team and nobody paid against terms.
  - Northsound Ferries, in the request: “We are happy when most ordinary messages are closed without my team, and nobody is paid against our terms.”
  - Moira Tait, passenger services manager, answer 2.1: “Three out of four ordinary messages closed without my team, and nobody paid against our terms.”
  - Why: 3 of 4 restates Three out of four in numerals; no new number.
  - Not in those words: 3, 4

## Every case, to its end

The statements above, worked out for each case that they name.

- **C1-early-refund** First: Refund fare less £12 fee to payer card, port charge kept. Names C1. It ends: closed, waits for nobody
- **C2-mid-choice-voucher-or-move** First: Offer choice: voucher for fare less fee OR free move; customer picks. App waits. If that is not possible: If move refused/full, give voucher choice still; if voucher declined, do move. It ends: awaiting_passenger when choice missing, else closed
- **late-two-days-or-less-or-after-departure-nothing** First: Give nothing, tell why. Names term. It ends: closed, waits for nobody
- **C3-our-cancel-or-2h-plus-late** First: Put fare on next sailing with room on same route at once, tell how to decline. If that is not possible: If next sailing full/refused or passenger already declined, refund whole fare plus port charge with no fee to payer. It ends: closed if moved/refunded, awaiting_passenger if waiting choice
- **C4-saver-no-cancel-no-move** First: Give nothing, no voucher, no move. Names C4. It ends: closed, waits for nobody
- **C7-ill-with-note-late-refund** First: Refund fare less fee to payer even if late, when illness plus doctor note stated. It ends: closed, waits for nobody
- **C7-ill-no-note-mentioned** First: Ask for doctor note, give nothing yet. It ends: awaiting_passenger, waits for passenger
- **C8-writer-not-booker** First: Give voucher only in writer's own name, no refund, no move. Amount per otherwise applicable term less fee. It ends: closed, waits for nobody
- **C9-one-leg-of-return-cancelled** First: Value cancelled crossing as fare-paid x list-price-leg / sum-list-prices, then apply timing term. It ends: closed or awaiting_passenger per timing
- **C10-over-200-approval** First: Ask yes in #refund-desk for single refund or voucher amount, do no money move until yes. If that is not possible: If declined, give no money, tell passenger with term C10. It ends: with_agent, waits for approval.decided from #refund-desk
- **C11-to-person-no-money-decision** First: Make no money decision, leave to person with memo, tell passenger handed over. It ends: with_agent, waits for agent
- **C12-missing-ref-or-email** First: Ask for booking reference or booking email, do nothing else. It ends: awaiting_passenger, waits for passenger
- **asks-other-outcome-than-rule-gives** First: Do what they ask for with all money limits for this case, ask when they have not said which allowed outcome. If that is not possible: If no rule allows what they ask, refuse with term and hand to person only then. It ends: closed if granted, awaiting_passenger if need choice, with_agent only where no rule allows request **Our default: nobody said what happens first.**
- **writes-again-or-asks-status-after-settled** First: Move nothing new, tell what was done with term and remaining cap if any. It ends: closed, waits for nobody **Our default: nobody said what happens first.**
- **C6-already-paid-or-given-remainder** First: Pay only remainder up to fare-paid less prior refunds/vouchers on fare, fee off first. If that is not possible: If nothing left, move nothing and tell what was done. It ends: closed, waits for nobody

## Services the app may use

- `cases_read`: Read one passenger message by its reference.
- `cases_answer`: Send the passenger an answer.
- `cases_memo`: Leave a memo on a case that only staff can read.
- `cases_set_state`: Set a case to open, awaiting_passenger, with_agent or closed.
- `cases_cancellations`: How often a passenger cancelled in the last N days.
- `bookings_read`: One booking with its sailing, its fares and the port charge. Amounts in pence.
- `bookings_search`: The references of a passenger's bookings, by passenger id or email address.
- `bookings_refund`: Give money back for one fare, or for the port charge, on the card that paid. In pence.
- `bookings_voucher`: Issue a travel voucher for one fare to a passenger id. In pence.
- `bookings_move`: Move one fare to another sailing, described by its day and time.
- `bookings_next_sailing`: Put one fare on the next sailing with room on the same route. Refused when it is full.
- `bookings_departing`: The bookings that depart from one day to another, both included. Days as YYYY-MM-DD.
- `harbour_file_numbers`: File the week's numbers with the harbour office. The week as YYYY-Www.
- `chat_ask_approval`: Ask a colleague to approve an amount, in pence. The decision comes later as an approval.decided event.
- `chat_read_approval`: A request for approval, and its decision when there is one.
- `chat_write`: Write in a channel.
- `terms_list`: The pages of our terms.
- `terms_read`: One page of our terms.

## Said, but used by no statement

- 3.1 Callum Reid, revenue manager: “I'm not sure I can help with that one.”
- 3.2 Callum Reid, revenue manager: “Try asking me something more specific, or ask a colleague.”
