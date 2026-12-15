# What Marrow Lane Rehearsal Rooms's people told us

The request:

> We rent rehearsal rooms to bands, by the hour, in one building. Around 250 booking messages a week come in and my two front-desk people cannot keep up. We want software that reads each message, books, moves or cancels, takes or returns the deposit, and writes back. Anything unusual should come to us. We will be happy when the desk only sees the unusual ones and nobody turns up to a room that is taken.

## 1. To Marco Silva, front desk lead

When a booking message comes in, what are all the things a customer might be asking for? I mean: new booking, change a booking, cancel, ask a question, something else? And what words or details tell you which one it is?

*Why we asked: The whole app hangs on classifying each message; we need the full list of request types and how to tell them apart.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P5: under-18s need an adult's name and phone number on the booking.

## 2. To Marco Silva, front desk lead

Walk me through a new booking: what must the message contain before you can book a room, and what do you do when something is missing or unclear (for example they name no time, or two things conflict)?

*Why we asked: We need required fields and the fallback when a message is incomplete or ambiguous.*

> P5: under-18s need an adult's name and phone number on the booking. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked. If the date, the hours or the band's name is missing, ask for it and hold nothing. We write like friends, short, always with the room, the day and the hours, and sign "The Marrow Lane desk".

## 3. To Marco Silva, front desk lead

What are the rules for saying yes or no to a new booking? Rooms, hours, how far ahead, minimum or maximum hours, and what exactly counts as the room being already taken?

*Why we asked: The booking decision logic and double-booking definition are the core of the app.*

> P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 4. To Marco Silva, front desk lead

What happens with the deposit? How much is it, when is it taken, when is it returned, and what happens to it if the customer cancels, moves, or does not turn up?

*Why we asked: Deposit take and return, including cancellation outcomes, must be exact or money goes wrong.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept.

## 5. To Marco Silva, front desk lead

What are the rules for moving or cancelling a booking the customer already has? Is there a cutoff time before the slot where the rules change, and are there fees or lost deposit beyond it?

*Why we asked: Change and cancellation rules, including any time cutoffs and fees.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm.

## 6. To Marco Silva, front desk lead

Which bookings or messages do you and Lena consider unusual, meaning the desk should see them instead of the app handling them alone? Please be specific about what makes something unusual.

*Why we asked: The client's happiness depends on the desk seeing only unusual cases; we need the boundary.*

> P5: under-18s need an adult's name and phone number on the booking.

## 7. To Iris Wu, keeps the books and the systems

How will you and Lena measure after a month whether this app is working well? What numbers or outcomes would tell you it succeeded?

*Why we asked: Success measure, asked early so the design can be checked against it.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 8. To Iris Wu, keeps the books and the systems

Where do bookings, deposits, and customer details live today, and which systems would the app need to read or write? What should happen if one of those systems is down or returns something unexpected?

*Why we asked: System list and failure handling determine what the app can actually do and how it fails safely.*

> The calendar is slow on Monday mornings and may answer 503. Wait and try again, and never book blind. Test cards only for now.

## 9. To Marco Silva, front desk lead

What is each room, what does each cost per hour, and does the price ever change (weekends, evenings, discounts)? The app needs to compute the room price and the 30% deposit, so it needs the exact rates.

*Why we asked: Deposit = 30% of room price rounded up; app needs rates to price bookings and take deposits.*

> P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 10. To Marco Silva, front desk lead

After a move, what happens to the deposit if the new slot has a different price? For example a higher or lower rate, or a room change - is more charged or a part refunded?

*Why we asked: The app takes and returns deposits and must know whether a move triggers a top-up or partial refund.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 11. To Marco Silva, front desk lead

When a customer cancels 48+ hours out and the deposit is returned, does any fee come off, or does the full deposit go back? And what counts as the start time for the 48 hours - the booked start of the slot?

*Why we asked: Determines exact refund amount and how the app computes the cutoff.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 12. To Marco Silva, front desk lead

How does the customer pay the deposit and how does it come back - to the original payment method, as store credit, or some other way? And can the app decide refunds on its own, or does a person have to approve any of them?

*Why we asked: Determines when the app uses refund/credit tools and when it must request approval.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm.

## 13. To Marco Silva, front desk lead

What exactly does a move look like in a message - and if the new time is not available, is that a failed move, or does it become something else? Also, can a move change rooms or just the time?

*Why we asked: App must classify requests and decide outcomes; needs to know move semantics and conflicts.*

> P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P5: under-18s need an adult's name and phone number on the booking. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 14. To Marco Silva, front desk lead

What is the minimum and maximum time a room can be booked for, and how far ahead can someone book? Can they book for today or tonight?

*Why we asked: Rules for saying yes or no to a new booking.*

> P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 15. To Marco Silva, front desk lead

If the same customer sends the same message twice, or two bands claim the same slot, what do you do - who wins, and how do you tell a duplicate from a real second request?

*Why we asked: App must handle repeats and double bookings without over-releasing or double-refunding.*

> P5: under-18s need an adult's name and phone number on the booking.

## 16. To Marco Silva, front desk lead

What do you say back to the customer in each case - confirmation, cancellation, move, refusal, no-show? What must every message always contain, and do you contact them by phone ever, or only in writing?

*Why we asked: Tone and required content of every outgoing message.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept. P5: under-18s need an adult's name and phone number on the booking. We write like friends, short, always with the room, the day and the hours, and sign "The Marrow Lane desk".

## 17. To Lena Fox, owner

How will you and Iris decide after a month whether this app is working? What numbers or outcomes would tell you it succeeded or failed?

*Why we asked: The client said the desk should only see unusual messages and no double-booked rooms; Iris did not know, so I need the owner's own measure of success.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 18. To Lena Fox, owner

What is each room, and what does each cost per hour? Does the price ever change - weekends, evenings, discounts for anyone? The app must compute the price and the 30% deposit, so I need the exact rates.

*Why we asked: Marco only repeats the closing-hour rules; the app cannot compute price or deposit without the real rate table.*

> P7: giving back more than $120 in one go needs my yes first. $120 is fine without me.

## 19. To Iris Wu, keeps the books and the systems

How is the deposit paid by the customer, and how is it returned when a cancellation 48 hours or more out qualifies? Original payment method, store credit, or something else - and can the app decide refunds alone or must a person approve any of them?

*Why we asked: The app must take and return deposits automatically; I need the payment path and any approval threshold.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 20. To Lena Fox, owner

What exactly does it mean for a room to be 'already taken'? Do two bookings back to back touch, is there buffer time between them, and if a slot partially overlaps an existing booking, is the whole thing refused?

*Why we asked: The app must decide yes or no on availability alone; an overlap rule I have to guess would cause double-booked rooms.*

> P9: a band that still owes us money cannot book until it has paid.

## 21. To Lena Fox, owner

When a second move counts as a cancellation, what happens to the deposit? Is it treated as a cancellation at that moment - so it goes back only if we are still 48 hours or more from the start?

*Why we asked: The rule says a second move becomes a cancellation but not whether the 48-hour deposit rule applies at that point.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 22. To Lena Fox, owner

How far ahead can someone book, what is the minimum and maximum hours for one booking, and can a room be booked for today or tonight?

*Why we asked: Marco only repeats the closing-time rules; the app needs booking limits to accept or refuse on its own.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 23. To Lena Fox, owner

When a booking message comes from or names an under-18 band with no adult's name and phone number, what should the app do - refuse, ask for it, or send it to the desk? And who counts as the adult?

*Why we asked: P6 states the requirement but not the outcome when it is missing, which the app will face on live messages.*

> P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk. The app only says that we got the message. P9: a band that still owes us money cannot book until it has paid.

## 24. To Lena Fox, owner

If two bands ask for the same slot, or the same customer sends the same message twice, who wins and how do you tell a duplicate from a real second request?

*Why we asked: The app must pick one outcome on its own without guessing; Marco had nothing on this.*

> P9: a band that still owes us money cannot book until it has paid.

## 25. To Marco Silva, front desk lead

If you and the desk look back after a month with this app running, what would tell you it is working — what would make you say 'keep it'? Fewer messages reaching the desk? No double-booked rooms? Something else you can point to?

*Why we asked: The client's own success measure drives which requests the app must handle alone versus send to the desk; no one has answered this yet.*

> P5: under-18s need an adult's name and phone number on the booking. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 26. To Lena Fox, owner

When a booking message names an under-18 band but gives no adult's name and phone number, what should the app do? I can see three readings: refuse the booking, ask for the details and hold nothing, or send it to the desk. Which one is right?

*Why we asked: P5 requires adult details but nobody has said what the app does when they are missing; this decides the whole under-18 flow.*

> P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk. The app only says that we got the message. P9: a band that still owes us money cannot book until it has paid.

## 27. To Marco Silva, front desk lead

When a second move counts as a cancellation, what happens to the deposit? Does it go back only if we are still 48 hours or more before the start, like a normal cancellation, or is it kept no matter what?

*Why we asked: The app must compute the deposit outcome for every second move; the rule combination is still unconfirmed.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 28. To Marco Silva, front desk lead

If a move lands on a room or time with a different price, what happens to the deposit — is the difference charged or refunded, or does the original deposit stay as it is?

*Why we asked: The app must know whether to charge or refund money after a move to a higher- or lower-priced slot.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 29. To Marco Silva, front desk lead

When a cancellation 48 hours or more out qualifies for the deposit back, does the whole deposit return to the original payment method, with no fee taken off?

*Why we asked: Determines whether the app refunds the full deposit amount or applies a deduction, and which refund path to use.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 30. To Marco Silva, front desk lead

For the 48-hour cancellation rule, what exactly is the time counted from — the booked start hour of the slot, or the moment we confirmed the booking?

*Why we asked: The app must compute the cutoff precisely to decide refund vs kept deposit.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough.

## 31. To Iris Wu, keeps the books and the systems

When a deposit is returned to a customer, does it go back to the original payment method, or is it given as store credit? And are deposits taken through the payments system you keep?

*Why we asked: Decides which payments tool the app uses for returns and how the money moves; nobody has answered the mechanics yet.*

> The calendar is slow on Monday mornings and may answer 503. Wait and try again, and never book blind.

## 32. To Lena Fox, owner

Besides damage to gear, injuries, mentions of a lawyer, under-18 bands, and bands that still owe money — what other kinds of messages or bookings must always come to the desk instead of being handled by the app alone?

*Why we asked: Defines the full 'send to a person' list so the app knows every case that must never be auto-handled.*

> P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk. The app only says that we got the message. P9: a band that still owes us money cannot book until it has paid.

## 33. To Marco Silva, front desk lead

When a booking message doesn't name a room, how do you pick one for them? What rooms exist besides the drum room, and does anything about the band (size, gear, what they play) decide which room they get?

*Why we asked: The app must choose or propose a room when none is named, and must know the full room list to check availability.*

> P5: under-18s need an adult's name and phone number on the booking. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked. If the date, the hours or the band's name is missing, ask for it and hold nothing.

## 34. To Marco Silva, front desk lead

The 20-minute no-show rule: who notices that 20 minutes have passed — does the desk person watch the clock, or should the app do it by itself? And when it happens, does the app release the room and keep the deposit on its own, or does a person have to do that?

*Why we asked: No-shows happen at a time, not in a message. The app needs to know whether it runs this rule itself as a scheduled job or leaves it to the desk.*

> P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 35. To Marco Silva, front desk lead

What kinds of customer messages come in that are not a new booking, a move, or a cancellation — questions about gear, parking, prices, something else? Which of those can the app answer by itself, and which go to the desk?

*Why we asked: The app will meet these messages and must route each one; right now only book/move/cancel and the desk-escalation cases are covered.*

> P1: cancel 48 hours or more before the start and the whole deposit goes back. Later than that, we keep it. Exactly 48 hours is early enough. P2: a booking can be moved once for free, up to 24 hours before. The second move counts as a cancellation. P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P5: under-18s need an adult's name and phone number on the booking.

## 36. To Lena Fox, owner

How is the deposit actually taken from the customer today, and how is it given back — card through a payment system, cash at the desk, bank transfer? The app has refund and credit tools, so I need to know which one matches how you really do it.

*Why we asked: Every deposit return the app makes depends on which payment path is real; nobody has answered this yet.*

> P8: damage to gear, an injury, or anyone who mentions a lawyer goes to the front desk. The app only says that we got the message. P9: a band that still owes us money cannot book until it has paid.

## 37. To Lena Fox, owner

Your rule that giving back more than $120 needs your yes first: is $120 counted per single refund, per customer, or per day? And if a 48-hour-out cancellation would return $130, does the app wait for your approval before telling the customer anything?

*Why we asked: The app must know when to call teamchat_request_approval and what it tells the customer while waiting.*

> P7: giving back more than $120 in one go needs my yes first. $120 is fine without me.

## 38. To Lena Fox, owner

For the 48-hour cancellation rule, what exactly is the time counted from — the booked start hour of the room slot, or the moment we confirmed the booking? And does 'exactly 48 hours before' count as early enough?

*Why we asked: The app computes this cutoff automatically; an off-by-one in the anchor decides whether a deposit is returned or kept.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 39. To Lena Fox, owner

You said a band that still owes you money cannot book until it has paid. Where does the list of who owes money live, and how would the app know a band is on it? Does a band that owed and then paid get removed right away?

*Why we asked: The app must refuse or hold these bookings, but it can only do that if there is a place it can look the debt up.*

> P9: a band that still owes us money cannot book until it has paid.

## 40. To Iris Wu, keeps the books and the systems

If the payments system or the helpdesk itself is down or returns something unexpected — not just the slow calendar — what should the app do then? Same wait-and-retry, never act blind, or something different for money actions like taking a deposit?

*Why we asked: The app takes deposits live; it needs a rule for each system failing, not just the calendar's Monday slowness.*

> The calendar is slow on Monday mornings and may answer 503. Wait and try again, and never book blind.

## 41. To Iris Wu, keeps the books and the systems

You keep the books, so you must know the rates: what is each room called, and what does each cost per hour? Does the price change on weekends, evenings, or for anyone? I need the exact numbers to compute the price and the 30% deposit.

*Why we asked: The app cannot compute the room price or the 30% deposit without the exact rates for every room.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 42. To Iris Wu, keeps the books and the systems

When a deposit has to go back to a customer, do you send it to the original payment method or give store credit? And does the full amount go back, or is anything held back? Does this differ between a 48-hour-out cancellation and anything else?

*Why we asked: Decides whether the app calls refund, credit, or asks the desk, and what amount it returns in each case.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 43. To Iris Wu, keeps the books and the systems

For the 48-hour cancellation rule, what moment is the 48 hours counted from: the booked start hour of the room slot, or the moment we confirmed the booking? And does exactly 48 hours count as early enough?

*Why we asked: The app must decide refund vs keep at a boundary; wrong reference point flips the outcome.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 44. To Iris Wu, keeps the books and the systems

A booking can be moved once free, and the second move counts as a cancellation. When that happens, is the deposit then treated exactly like a normal cancellation at that moment — back only if we are still 48 hours or more from the start, kept otherwise?

*Why we asked: The app must know what to do with the deposit when a second move arrives.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 45. To Iris Wu, keeps the books and the systems

When a booking is moved to a slot with a different price — a higher or lower rate, or a different room — is the extra charged, the difference refunded, or does the original deposit stay as it is?

*Why we asked: The app must know whether to charge or refund a difference after a move.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 46. To Iris Wu, keeps the books and the systems

Lena said a band that still owes money cannot book until it has paid. Where does that list live — a system, the books, someone's head? How would the app know a band owes money, and is a band removed right away once it pays?

*Why we asked: The app must be able to check this rule automatically or know it cannot and must send the booking to the desk.*

> The calendar is slow on Monday mornings and may answer 503. Wait and try again, and never book blind. Test cards only for now.

## 47. To Marco Silva, front desk lead

Two bands ask for the same slot before either is confirmed — who wins, first come or something else? And when the same customer sends the same message twice, how do you tell it is a duplicate and not a real second request?

*Why we asked: The app must handle two requests for one slot and repeated messages without double-booking or double-refunding.*

> P5: under-18s need an adult's name and phone number on the booking.

## 48. To Marco Silva, front desk lead

An under-18 band books with no adult's name and phone number. I can see three readings of your rule: refuse outright, ask for the details and hold nothing, or send it to the desk. Which is right, and who counts as the adult — anyone over 18 named by the band?

*Why we asked: The app must know its exact action on an under-18 booking missing the adult details.*

> P5: under-18s need an adult's name and phone number on the booking.

## 49. To Marco Silva, front desk lead

The 20-minute no-show: should the app itself watch the clock, release the room and keep the deposit automatically, or does a person always do that? And can the app answer simple questions that are not bookings — parking, gear, prices — or do all of those go to the desk?

*Why we asked: Decides whether the app runs a scheduled check and how it treats non-booking messages.*

> P3: the deposit is 30% of the room price, rounded up to the next whole dollar, and it is taken when we confirm. P4: after 20 minutes without a word it is a no-show: the room is released and the deposit is kept. P6: the drum room closes at 21:00, and all rooms close at 23:00. On Sundays nothing with drums is booked.

## 50. To Lena Fox, owner

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> P7: giving back more than $120 in one go needs my yes first. $120 is fine without me.

## 51. To Marco Silva, front desk lead

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 52. To Iris Wu, keeps the books and the systems

Thinking about the work this app will take over: what have we not asked you about that a new colleague would get wrong in their first weeks? Which special cases, exceptions or limits do you deal with that nobody wrote in the request?

*Why we asked: what we did not think of*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 53. To Lena Fox, owner

What are all the rehearsal rooms and their exact hourly rates, and do rates change on weekends or evenings?

*Why we asked: our default M17: Until the list of rooms and their exact hourly rates are provided, hand over booking requests that require calculating a room price and 30% deposit to the front desk rather than guess*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 54. To Marco Silva, front desk lead

When an under-18 band books without an adult's name and phone number, should the app ask for them and hold nothing, or send it to the desk?

*Why we asked: our default M18: When an under-18 booking request does not include an adult's name and phone number, ask the customer for those details and hold nothing.*

> P5: under-18s need an adult's name and phone number on the booking.

## 55. To Iris Wu, keeps the books and the systems

Should returned deposits always go back to the original payment method with no fee deducted?

*Why we asked: our default M19: Return qualifying deposits to the original payment method, and when a refund exceeds $120, wait for Lena Fox's approval before issuing the refund or promising it to the customer.*

> I'm not sure I can help with that one. Try asking me something more specific, or ask a colleague.

## 56. To Iris Wu, keeps the books and the systems

Where is the record of bands that owe money kept, and how should the app handle errors from the payments or helpdesk systems?

*Why we asked: our default M20: If the app cannot verify whether a band owes money under P9, or if the payments or helpdesk system fails unexpectedly, do not move money or promise a booking; hand the ticket over to *

> The calendar is slow on Monday mornings and may answer 503. Wait and try again, and never book blind.
