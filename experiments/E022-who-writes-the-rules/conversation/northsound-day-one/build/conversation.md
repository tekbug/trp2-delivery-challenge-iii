# What Northsound Ferries's people told us

The request:

> We run ferries to the islands, and about 300 passengers a week write to us to cancel, change or complain about a booking. We want software that reads each message, looks up the booking, applies our cancellation terms, gives the money back or a travel voucher or another sailing, asks the passenger when something is missing, and leaves the difficult ones to my team. Larger refunds need a yes from revenue in our team chat first. The harbour office also wants our numbers every week, and we keep forgetting. Every answer should name the term it rests on. We are happy when most ordinary messages are closed without my team, and nobody is paid against our terms.

## 1. Page terms_read cancellation-terms

terms_read cancellation-terms

*Why we asked: the client wrote it down*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not.
> C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.
> C3: when we cancelled the sailing, or it left more than 2 hours late, put them on the next sailing first. If that is full, or they say they do not want it, give the whole fare back. Go by what the booking says about the sailing, not by what the passenger remembers.
> C4: saver fares cannot be cancelled or moved, unless C3 applies.
> C5: the administration fee is £12, once per booking, and it comes off refunds and vouchers. The port charge is not given back. Neither rule applies when C3 does: then there is no fee, and the port charge goes back too. Moving to another sailing costs nothing.
> C6: nobody gets back more than they paid for the fare, less what they already got back on it. The fee comes off the fare first, and then what was given before.
> C7: a passenger who is too ill to travel and has a doctor's note gets the money back less the fee, also when it is late. If they do not mention a note, ask for it and give nothing yet.
> C8: when the person who writes is not the one who made the booking, they get a voucher only, in their own name.
> C9: when only one crossing of a return fare is cancelled, it is worth the fare paid × the list price of that crossing ÷ the list prices of both.
> C10: any single refund or voucher above £200 waits for a yes in #refund-desk. £200 exactly does not.
> C11: leave it to a person when somebody was hurt, when they threaten us with a lawyer, when there is an open chargeback on the booking, when the booking is for a party of more than 9 people, or when the same passenger has cancelled more than 4 times in the last 180 days. Make no decision about money then.
> C12: we need the booking reference or an email address that belongs to a booking. Without either, ask and do nothing else.

## 2. To Moira Tait, passenger services manager

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> Three out of four ordinary messages closed without my team, and nobody paid against our terms.

## 3. To Callum Reid, revenue manager

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 4. To Isla Grant, booking desk lead

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> C7: a passenger who is too ill to travel and has a doctor's note gets the money back less the fee, also when it is late. If they do not mention a note, ask for it and give nothing yet.

## 5. To Ewan Shaw, IT

How will you measure the success of this app a month from now, and what would make you call it a failure?

*Why we asked: what success means*

> The case system drops out now and then with a 503. Try again after a moment.

## 6. To Moira Tait, passenger services manager

What kinds of passenger requests about a booking will the app meet - cancel, change, complain - and what decides between refund, voucher, move, or nothing, and who chooses when more than one is allowed?

*Why we asked: app must pick correct outcome per message*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 7. To Moira Tait, passenger services manager

For cancellation timing in C1-C2, what exact day and time counts as when they write, and what happens for requests after departure or very close?

*Why we asked: decides C1 vs C2 vs late rule*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Callum Reid, revenue manager

For the £12 fee, port charge, and voucher or move in C4-C5, what is paid or kept back, who pays the fee, and is a voucher or move ever topped up?

*Why we asked: app calculates amounts to refund or voucher*

> C5: the administration fee is £12, once per booking, and it comes off refunds and vouchers. The port charge is not given back. Neither rule applies when C3 does: then there is no fee, and the port charge goes back too. Moving to another sailing costs nothing.

## 9. To Isla Grant, booking desk lead

When part of a fare was already refunded, vouchered, or moved before, what does the app do with the rest - check C6 limit, reduce fee, or refuse again?

*Why we asked: prevents paying more than paid*

> C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.

## 10. To Moira Tait, passenger services manager

For C8 third-party writers and C11 frequent cancellers and large parties, who counts as a different person, and how does the app treat them differently?

*Why we asked: changes voucher name and escalation*

> C11: leave it to a person when somebody was hurt, when they threaten us with a lawyer, when there is an open chargeback on the booking, when the booking is for a party of more than 9 people, or when the same passenger has cancelled more than 4 times in the last 180 days. Make no decision about money then.

## 11. To Isla Grant, booking desk lead

For saver fares in C4 and any routes or sailings that are excluded, which fares or sailings can never be cancelled or moved except when we cancel?

*Why we asked: blocks refunds for saver fares*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not. C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies. C3: when we cancelled the sailing, or it left more than 2 hours late, put them on the next sailing first. If that is full, or they say they do not want it, give the whole fare back. Go by what the booking says about the sailing, not by what the passenger remembers. C4: saver fares cannot be cancelled or moved, unless C3 applies.

## 12. To Isla Grant, booking desk lead

For return fares where only one crossing is cancelled under C9, what happens to the other crossing - stays, can be moved, and how is the single fare value worked out?

*Why we asked: app must split return fares*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not. C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.

## 13. To Moira Tait, passenger services manager

When our sailing is cancelled or more than 2 hours late under C3, what counts as late or cancelled, and what does the app offer first - next sailing, refund, or choice?

*Why we asked: triggers full refund without fee*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 14. To Callum Reid, revenue manager

For refunds or vouchers over £200 in C10, where does the app ask for yes, what amount counts, and what does it do until the yes comes?

*Why we asked: app must pause large payouts for approval*

> C10: any single refund or voucher above £200 waits for a yes in #refund-desk. £200 exactly does not.

## 15. To Moira Tait, passenger services manager

For C11 hurt, lawyer threat, chargeback, large party, frequent canceller, what must the app always leave to your team and make no money decision on?

*Why we asked: app must escalate difficult cases untouched*

> C11: leave it to a person when somebody was hurt, when they threaten us with a lawyer, when there is an open chargeback on the booking, when the booking is for a party of more than 9 people, or when the same passenger has cancelled more than 4 times in the last 180 days. Make no decision about money then.

## 16. To Isla Grant, booking desk lead

For C12 missing booking reference or email, and when the booking is not found, what does the app ask the passenger and what does it hold off doing?

*Why we asked: app must ask for missing lookup details*

> C12: we need the booking reference or an email address that belongs to a booking. Without either, ask and do nothing else.

## 17. To Ewan Shaw, IT

For the same passenger message arriving twice, what tells the app it is a repeat and what should it do the second time?

*Why we asked: app must not pay twice on repeats*

> Every call that changes something wants an idempotency key. A decision can reach you twice.

## 18. To Ewan Shaw, IT

For case system 503 errors and other service failures in our list, what goes wrong and what should the app do - retry, wait, or leave to staff?

*Why we asked: app must handle outages without loss*

> Every call that changes something wants an idempotency key. A decision can reach you twice. The case system drops out now and then with a 503. Try again after a moment.

## 19. To Ewan Shaw, IT

For approval.decided events and the weekly harbour numbers job, which events come outside messages, when, and what does the app do with each?

*Why we asked: app needs scheduled and async work*

> Approvals go to #refund-desk. The decision comes later as an approval.decided event. The app gets a schedule.weekly_numbers job on Mondays, with the week in it, like 2027-W09. It can reach you twice. It files with harbour_file_numbers.

## 20. To Moira Tait, passenger services manager

For every answer to passengers, what tone should the app use, what must each message contain, and how is it signed including naming the term?

*Why we asked: every answer must name term and format*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 21. To Ewan Shaw, IT

For trying the app on the practice copy of services, which bookings, cases and messages by their ids should it use?

*Why we asked: need test ids to trial the app*

> The practice copy has messages DEMO-1 to DEMO-8 and bookings NS-901 to NS-908 in it. The case system drops out now and then with a 503. Try again after a moment.

## 22. To Moira Tait, passenger services manager

The app gets a scheduled job called weekly numbers (schedule.weekly_numbers). What exactly has to come out of it, for which period? Which records count and which are left out? And what goes wrong when it is done late, twice or not at all?

*Why we asked: whoever knows that a job comes seldom knows what belongs in it*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Callum Reid, revenue manager

The app gets a scheduled job called weekly numbers (schedule.weekly_numbers). What exactly has to come out of it, for which period? Which records count and which are left out? And what goes wrong when it is done late, twice or not at all?

*Why we asked: whoever knows that a job comes seldom knows what belongs in it*

> C6: nobody gets back more than they paid for the fare, less what they already got back on it. The fee comes off the fare first, and then what was given before.

## 24. To Isla Grant, booking desk lead

The app gets a scheduled job called weekly numbers (schedule.weekly_numbers). What exactly has to come out of it, for which period? Which records count and which are left out? And what goes wrong when it is done late, twice or not at all?

*Why we asked: whoever knows that a job comes seldom knows what belongs in it*

> C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies. The harbour office gets two numbers each Monday for the week that has just begun, Monday to Sunday: how many bookings depart in it, and how many people are in those bookings together. Leave out sailings that we cancelled. File it once for each week: a second filing counts as a correction, and then they ring us.

## 25. To Ewan Shaw, IT

The app gets a scheduled job called weekly numbers (schedule.weekly_numbers). What exactly has to come out of it, for which period? Which records count and which are left out? And what goes wrong when it is done late, twice or not at all?

*Why we asked: whoever knows that a job comes seldom knows what belongs in it*

> Every call that changes something wants an idempotency key. A decision can reach you twice. The app gets a schedule.weekly_numbers job on Mondays, with the week in it, like 2027-W09. It can reach you twice. It files with harbour_file_numbers.

## 26. To Isla Grant, booking desk lead

About outcomes for cancel/change messages: what kinds of requests will the app meet, and what decides between refund vs voucher vs move vs nothing, and who chooses when both voucher and move are allowed?

*Why we asked: app must pick correct outcome per terms*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not. C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies. C7: a passenger who is too ill to travel and has a doctor's note gets the money back less the fee, also when it is late. If they do not mention a note, ask for it and give nothing yet.

## 27. To Callum Reid, revenue manager

About outcomes for cancel/change messages: when C2 allows voucher or move, who chooses - passenger or app - and what does app do until they choose?

*Why we asked: app must not guess passenger choice*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 28. To Isla Grant, booking desk lead

About time for C1/C2: what exact timestamp counts as when they write, how are calendar days counted to departure day, and what happens for 2 days or less or after departure?

*Why we asked: app needs day-count boundary*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not. C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies. Keep answers short and friendly, name the term, like C1, and sign "Northsound Ferries".

## 29. To Isla Grant, booking desk lead

About not_as_promised when we cancel or sail 2+ hours late under C3: what counts as cancelled/late in booking data, and what does app offer first - next sailing, refund, or choice?

*Why we asked: app must prioritize next sailing*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not. C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies. C3: when we cancelled the sailing, or it left more than 2 hours late, put them on the next sailing first. If that is full, or they say they do not want it, give the whole fare back. Go by what the booking says about the sailing, not by what the passenger remembers.

## 30. To Isla Grant, booking desk lead

About special_people under C8: when writer is not booker, how do we tell, and what does voucher-only in their own name mean in practice?

*Why we asked: app must restrict third-party payout*

> C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies. C8: when the person who writes is not the one who made the booking, they get a voucher only, in their own name. Keep answers short and friendly, name the term, like C1, and sign "Northsound Ferries".

## 31. To Isla Grant, booking desk lead

About writing to passengers: what tone to use, what must every answer contain, how is it signed, and how is the term named?

*Why we asked: app must format answers per client*

> Keep answers short and friendly, name the term, like C1, and sign "Northsound Ferries".

## 32. To Callum Reid, revenue manager

About money for C5 fee and port charge: is fee once per booking even across multiple fares/messages, who bears it, and is voucher/move ever topped up?

*Why we asked: app must cap payouts correctly*

> C5: the administration fee is £12, once per booking, and it comes off refunds and vouchers. The port charge is not given back. Neither rule applies when C3 does: then there is no fee, and the port charge goes back too. Moving to another sailing costs nothing.

## 33. To Isla Grant, booking desk lead

About already_done under C6: when part of fare was already refunded/vouchered/moved, how is remaining cap worked out with fee first then prior returns?

*Why we asked: app must not overpay*

> C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.

## 34. To Isla Grant, booking desk lead

About to_a_person under C11: which cases must always go to your team with no money decision - hurt, lawyer threat, chargeback, party over 9, frequent canceller - and what does the app do with them?

*Why we asked: decides human handoff vs auto-close*

> C1: a passenger who cancels 14 days or more before the day of departure gets the fare back, less the fee. Count calendar days from the day they write to the day of departure: 14 is early enough, 13 is not. C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.

## 35. To Moira Tait, passenger services manager

About approval under C10: for a single refund or voucher above £200, where does the app ask for yes, what amount counts, and what does it do until the yes comes?

*Why we asked: gates payouts over threshold*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 36. To Moira Tait, passenger services manager

About money under C5: is the £12 fee once per booking even across fares and messages, is port charge ever returned, and is a voucher or move ever topped up?

*Why we asked: determines payout amounts*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 37. To Moira Tait, passenger services manager

About missing under C12: when booking reference or email is missing or not found, what does the app ask the passenger and what does it hold off doing?

*Why we asked: blocks lookup and action*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 38. To Moira Tait, passenger services manager

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 39. To Callum Reid, revenue manager

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> C10: any single refund or voucher above £200 waits for a yes in #refund-desk. £200 exactly does not.

## 40. To Isla Grant, booking desk lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> C7: a passenger who is too ill to travel and has a doctor's note gets the money back less the fee, also when it is late. If they do not mention a note, ask for it and give nothing yet.

## 41. To Ewan Shaw, IT

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> The case system drops out now and then with a 503. Try again after a moment.

## 42. To Moira Tait, passenger services manager

Your rules are numbered. Is there a rule C13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 43. To Callum Reid, revenue manager

Your rules are numbered. Is there a rule C13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 44. To Isla Grant, booking desk lead

Your rules are numbered. Is there a rule C13, and what does it say?

*Why we asked: a number nobody has explained*

> C2: from 13 days down to 3 days before departure there is no money back. They choose between a travel voucher for the fare less the fee, and a move to another sailing. With 2 days or less, or after the departure, we give nothing, unless C3 or C7 applies.

## 45. To Ewan Shaw, IT

Your rules are numbered. Is there a rule C13, and what does it say?

*Why we asked: a number nobody has explained*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 46. To Isla Grant, booking desk lead

What do you do first in this case: asks-other-outcome-than-rule-gives? And what if that is not possible?

*Why we asked: nobody said it: Carry out what rule leaves open; if rule closes with only/not, do rule outcome and refuse other.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 47. To Ewan Shaw, IT

What do you do first in this case: asks-other-outcome-than-rule-gives? And what if that is not possible?

*Why we asked: nobody said it: Carry out what rule leaves open; if rule closes with only/not, do rule outcome and refuse other.*

> The case system drops out now and then with a 503. Try again after a moment.

## 48. To Isla Grant, booking desk lead

What do you do first in this case: writes-again-or-asks-status-after-settled? And what if that is not possible?

*Why we asked: nobody said it: Move nothing, tell what was done, name term, give remaining cap if any.*

> Keep answers short and friendly, name the term, like C1, and sign "Northsound Ferries".

## 49. To Ewan Shaw, IT

Practice copy ids are not app behaviour; ignore for live logic?

*Why we asked: our default M20: Default: DEMO-1 to DEMO-8 and NS-901 to NS-908 are practice data only, not live rules.*

> The practice copy has messages DEMO-1 to DEMO-8 and bookings NS-901 to NS-908 in it. Everything runs in test mode.
