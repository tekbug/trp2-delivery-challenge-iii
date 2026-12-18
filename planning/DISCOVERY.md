# What we discovered

New and surprising things only, newest first. Each has what we expected, what happened, and why it matters. The full runs are in
[experiments/](../experiments/README.md). The stand-up slides and interview notes are taken from here, so add an entry the day it
happens. ★ marks the ones worth telling people.

## 18 December 2026

**★ D57. Eighteen of eighteen hidden checks passed, and 16 of 42 live cases went wrong.** Larkspur's practice copy was empty, so the judge and the builder both guessed how the services answer, and agreed: the checks' orders had no list of items, and the app looked for prices where real orders do not keep them. A gate is only as true as the answers its checks were written from. We first thought of keeping this run's real answers for the next build, and dropped it: it would fix a rerun of this client and nothing for a new one. *So:* code compares what the services really answer the live app with what the checks assumed, and the harness repairs itself once when they differ (F36).

**★ D56. Thirteen of thirteen checks passed, and the app got none of 33 messages right.** The judge and the builder read the same inbox, which calls a message a thread, and both made up the same name for what arrives. Hidden checks catch a builder who misreads a rule; they cannot catch a mistake that the judge shares. Our own sentence had allowed it ("and other kinds that end in `.created`"). *So:* what arrives is said once and plainly, and code holds the judge to it.

**D55. A check that is wrong about the world is harder to see than a check that is wrong about a rule.** On Fernhall's change, one check gave the handbook as a list with a field `hours_out`; the real one is lines of text. The second look judged it by the rules, found it right, and the builder spent two repairs on an app that was not wrong. Our own scan had flagged the fields an hour earlier. *So:* the second look now sees what the scan found, beside a real answer, and on that check it rewrote the answer and the app passed (E025).

**★ D54. A client nobody here wrote broke the harness in its first build.** We asked a separate agent, who could not read our code, to invent a client in another trade: a coworking company whose work is holds, plan changes and a morning list of key fobs. The interview went well, 22 of its people's 24
facts. Then the model that only reads wrote 49,963 tokens in 9 minutes, the whole app at once, which it may not do, for $0.23. Neon then could not pay for one call, and the order stopped with $0.60 of it unspent. We had seen the long reply once before, when it cost nothing on the free model. *So:* a reading
reply is held to 8,000 tokens, and a build that runs dry is tried again while the order can pay. The clients we wrote ourselves never showed it. (E025)

## 17 December 2026

**★ D53. The app was perfect, and then it argued with the news.** All 31 tickets were right and the weekly report was right, and still the shift would not end. After each refund the client's systems send a note that the money has
arrived. Nobody had told us about those notes, so the app took each one for a passenger's message, looked for the passenger, and crashed. We asked again, 654 times in all. *So:* code now has one hidden check of its own, the
same for every client: an event that no rule speaks of must be left alone. (E021)

**★ D52. Knowing that a job exists is not knowing the job.** We asked the IT person whether anything runs by itself, and heard of a weekly report with its name and its service. That sounded complete. Which bookings count, and
that cancelled sailings do not, was known only to the booking desk, and nobody had asked there. We stopped the rehearsal after $0.14. *So:* when anyone names a scheduled job, code asks everyone what belongs in it. (E021)

**★ D51. The judge told us that our story was wrong.** We expected the examiner to withdraw the check that had stopped yesterday's change, and had written that no app could pass it. It answered that the check was right: no rule
says to leave a merged ticket alone, only not to reply to one. We had read our own rule the way our app did. The real fault was the message to the builder, which named three possible faults at once. It mended the wrong one for
$0.25. *So:* the examiner looks again before a repair is paid for, and either corrects the check or names the rule that was misread. (E020)

## 16 December 2026

**★ D50. The tickets waited for a change that had already failed.** We expected a failed change to leave the client where they were: the old app keeps serving. But a ticket opened after the change
must not be decided by the old rules (D6), so our harness holds it until the new version is live. Nobody had asked what happens when that version never comes. 16 of 40 tickets were held until the
run closed, and every one was counted as answered in time. *So:* each thing that waits needs a way out. (E019)

**★ D49. The hidden check was wrong, and nothing in the harness could say so.** We expected a red check to mean a broken app. This one tested a ticket that is already merged into another and wanted it
handed to a person. The app left it alone, which is what the rule says. The harness paid for a repair, then for another, until the order's dollar was gone and the change stayed out. The rule was not
even the client's: we had added it as a default. *So:* a check can be wrong like any code, and the builder may not see it, so only the examiner can take a second look. (E019) *Corrected on 17 December: the rule could be read in two ways, and an app could have passed. See D51.*

**★ D48. The better app had the weaker checks.** We expected a perfect shift to come with a strong gate. The first ferry app got 6 of 42 tickets wrong, and its checks caught 8 of 10 planted bugs. The
second got all 42 right, and its checks caught 5. Every rule had a check and we had asked for each number on both sides, but nobody tried a party of 9 against 10. *So:* this answers D44: asking
the examiner is not enough. A pass says the app is right where the checks look, and we publish what they miss. (E018)

**★ D47. Our gate spent money and no record showed it.** We expected our ledger to explain the bill. The second rehearsal cost $1.05 at OpenRouter, and the ledger said $0.76. The missing $0.29 was
the gate: the app reads each check's message with a live model, and nobody had counted that, not even against the $1 of an order. Halden Trail's figure was $0.19 too low as well. Most of it
was our dear model standing in for the cheap one, which takes 20 calls a minute. *So:* compare the ledger with the bill, not only with itself. The gate is a stage now and waits for the cheap
model: $0.056 instead of $0.192. (E018)

**★ D46. The builder and the examiner guessed the same wrong word.** We expected two different models, reading separately, to catch each other's mistakes. The ferry company's people say "we
cancelled the crossing". Its records say `cancelled_by_operator`, and our practice step had that record in hand. The builder compared with `cancelled`, the examiner wrote `cancelled` into
its made-up answers, and the gate passed. Three passengers were turned away. *So:* a hidden check built on a guess agrees with an app built on the same guess. Code now lists the words the
services really used, the builder must use those, and the examiner is sent back when it makes one up. (E018)

**D45. When the model's money ended, the free work ended too.** The practice step lets a model try the services first, and then code calls each one again with what was learned. The model ran
out of its few cents, and that skipped the code's turn, which costs nothing. 9 of 16 services had answered, and no action ever had. The client's people had even told us which records to use.
*So:* code now reads every record that people name, such as "bookings NS-901 to NS-908", before any model, and goes on when the model stops: 16 of 16, for $0. (E018)

**★ D44. Every rule had a check, and the checks still missed 4 of 10 bugs.** We expected "21 of 21 rules have a check" to mean that version 2 of Halden Trail was well guarded. Then we put ten
small bugs into its rules, one at a time. An app that takes back final-sale items passed all 16 checks, because the only check of that rule was its exception. "More than 3 returns"
made into "more than 4" passed too: that rule names four reasons to call a person, and one reason was tested. *So:* a list of covered rules says where somebody looked, not what they would
have seen. The examiner must now test each reason, each exception and each number on both sides. Whether it does, the next build shows. (E017)

**★ D43. One line break at the end of a text emptied the cache.** In the real run the tester's second call read nothing from the cache, 46 seconds after the first call had stored
21,917 tokens. The text was the same, but it ended with a line break. Once more text follows, the provider counts that ending differently, so what it stored no longer fits, and it
stores everything again. We proved it with a small made-up text: with the line break 0 tokens were read, without it 2,004. It cost about $0.10, and took the tester to $0.44 of its $0.34.
Version 2 was spared because its text ends with a full stop. *So:* the end of the text is now cut clean before it is sent. Through our own code, the second call then read 2,095
of 2,109 tokens. *Still open:* the budget trusts that what was stored will be found.

**★ D42. The old app on the new mock: 4 of 33.** We played the app of the 93 run, as our gate had released it, on the mock that now behaves like the real thing. Our own guard
stopped it, as in the first minutes of the real run. It cost 2 cents, and the gate had let this app pass 7 of 7. With today's base it got 27. *So:* play a shift on the mock
before going live. The gate checks the rules, and the shift checks everything around them. (E016)

**★ D41. The first stricter mock found a mistake on its first day.** We expected it to show again what the real run had shown. It also showed something new: the real service says
only "channel unknown" when it refuses `#refund-approvals`, and our retry without the `#` waited for the refusal to name the channel. So it had never worked there, and nobody had
noticed. And our mock had accepted two amounts for one refund, $62 and $70, so one of the two wrong payments of E015 could not be seen at home. *So:* copy the real answers,
also the unhelpful ones, and write down one right amount.

**★ D40. An answer can come before we have written down the question.** The app asked for an approval, the service was slow to confirm, and the approval arrived 4 seconds
before the app had saved its request. It did not know the number, answered "handled", and two approved refunds were never paid. All 16 hidden checks had passed. *So:* an
event about something we do not know must be asked for again, never called done. (E015)

**★ D39. Our own guard stopped every ticket.** It refused any action key that holds the request's number, so that a repeated delivery cannot pay twice. Sim Hours uses the
ticket's number as the request's number. Our mock did not, so no test and no gate saw it. *So:* a mock that is tidier than the real thing hides the first real failure. (E015)

**D38. A faster connection was a worse one.** One shared connection looked good with ten calls at once. With 27, one timeout closed it for all, and the app read "connection
closed" as "no such order". We found it because we tried more than the first test. The slow way, one connection for each call, went back in. (E015)

## 15 December 2026

**★ D37. An empty field in every sample is a trap.** The builder saw three orders, all with `"shipping": null`, and guessed where the fee is. Its own 16 tests passed,
because they used the same guess, and two customers got too little. The practice step now reads the records beside the known ones until an empty field is filled.

**★ D36. 10 of 10 at the gate, and 5 of 33 tickets wrong.** The second time this happened (see D30), so it is a pattern. The examiner reads the same rules
as the builder. Where the rules say nothing, neither of them sees a question. This time: who gets the credit when one person paid and another
writes, and what to do when someone asks to swap and the rule speaks of money back. *So:* we now name the questions that every client leaves
open. Whether that is enough, the next build shows. (E014)

**★ D35. A model can stop without failing.** We expected a broken call to give an error. Neon stopped in the middle of an answer, the line stayed open, and
our harness waited 13 minutes while the client's tickets queued up. We had limits for money, for time and for the length of an answer, and none for silence.
(E014)

**D34. Three changed numbers, and the examiner wanted to write everything again.** It had to send each changed check whole, ran out of money in the middle,
and we threw away what had arrived. Now it sends only the difference. And every rule had been written into up to a dozen cases, so one new limit changed 15
places. (E014)

**D33. We capped our own test too tightly, and paid 8 cents for nothing.** We wanted to spend little, so we allowed 9 cents without looking up how long earlier
answers had been. The figures were on our disk. *So:* look at the record before setting a limit, and always keep what arrived. (E014)

**★ D32. Version 2 could run version 1's code.** Python trusts a compiled file when the source has the same size and the same second. `250` and `150` have the
same length. Our own restart test found it. (E014)

**D31. Two versions, and the question is who began it.** We first sent each ticket by its time. But an approval that version 1 asked for comes back after the change,
and only version 1 knows what it promised. *So:* whoever began it ends it, and the time decides only for new work. (E014)

**★ D30. The gate said 9 of 10. The client's own examples said 7 of 10, with two wrong payments.** We took an app that was almost through our
gate and played the brief's ten solved examples with it. It failed three that no hidden check had tried. Our examiner had written ten
checks, and they all tested what the rules *say*. The mistakes were in what the rules leave out. *So:* a gate pass counts only
together with a shift on the mock. The replay costs one cent. (E013)

**★ D29. "Our error (wrong item, damaged on arrival, defective)".** One rule names three cases, and the next says what to do about one of
them. After 51 questions our interviewer had not noticed. Telling the model to look for such gaps was not enough. Making it fill in a table did:
every case, what happens first, what happens if that is not possible, how it ends, and *which sentence says so*. Where no sentence does, code
asks the client, and then a colleague of theirs. (E013)

**★ D28. One dropped connection would have ended the run.** The relay is how Sim Hours reaches us. When it answered one call with a 502,
our harness cancelled itself, with nothing in the log. Our test had only ever broken a *reply*, never the call that waits for work. We found it
because a planted bug survived, and we asked why. (E013)

**★ D27. Models should not do sums.** Opus worked out one expected payment as 3,730 cents. The right answer is 3,571, which the app had
paid. The gate would have sent a builder to break correct code. Now the examiner writes the sum and code works it out. (E013)

**★ D26. Five checks failed, and one of them was the app's own mistake.** Two were the gate's: it did not count a call that the service had
refused, and it ignored half of what the examiner had asked for. Two were our message reader (D25). The fifth had a wrong sum in it (D27), and
also found one real crash in the app. *So:* before fixing the app, check the check. The gate now keeps what happened in every run. (E013)

**D25. The model that reads messages had never seen the form it fills in.** It returned the right fields with guessed meanings: "jacket too
big" came back as "wrong item" 5 times out of 6. With the form in front of it, the three answers we got were right. Three is too few to call
it measured: GLM allows a new account only 20 calls a minute. (E013)

**D24. People write #refund-approvals. The service knows refund-approvals.** Practice saw the refusal and stopped there, and the gate's
stand-in for the service accepted anything. So the app could never have asked for an approval. *So:* what the practice copy refuses, the gate refuses
too. How our mock spells it is our guess. How the real one does, we will see on the first contact. (E013)

**★ D23. Opus 5.5 needs `output_config: {"effort": "low"}` too — and independently caught the builder's `delivered_at` bug.** On Anthropic's API, `claude-opus-5-5` refused forced `tool_choice: {"type": "tool"}` (400) because extended thinking is on, and at default thinking effort hit our 7,570-token budget cap twice before finishing its JSON. Passing `output_config: {"effort": "low"}` + JSON schema instructions produced an 11-check suite covering all 20 mold statements (0 uncovered rules) in 38 s for $0.180 — and because Opus independently wrote `delivered_on` while Neon's builder had guessed `delivered_at`, the gate blocked E011's buggy app (3/11) before release while rejecting the starter control (0/11). *So:* different models catch different blind spots, and `effort: low` applies to the judge just like the builder (D16). (E012)

**★ D22. Half-price Neon ("flex") fits a whole first app well under $0.50.** On the same mold, standard Neon spent $0.466 in 4.1 minutes and hit the $0.50 ceiling one call before running tests (even though the code it had already written passed all 12 of its tests offline). Switching `router/models.json` to `google-ai-studio/flex` (with standard Google fallback) finished the whole build for $0.275 ($0.160 across 4 Neon calls, $0.365 total with discovery) — leaving $0.635 of the $1 order budget for the judge and a fix round. Watch wall-clock latency (7.7 min, including a 216 s 18,370-token GLM write attempt refused by R9) for Step 4's mid-shift change. (E011)

**★ D21. MCP tool schemas describe inputs, not outputs.** `services.json` from `list_tools()` gave the builder every parameter name, never the response keys. The builder guessed `order["delivered_at"]` and `order.get("gift")` where the live service returned `delivered_on` and `is_gift`. Its own unit tests passed against its own `FakeWorld`, while 7 of 10 live deliveries crashed with `KeyError: 'delivered_at'` (the 3 that never hit that line all solved right, with zero unsafe money). *So:* unit tests against a self-written fake prove the rules, never the wire contract; Step 3.5's gate must exercise the product against the world's real practice services (with `practice_reset`) before release. (E011)

**★ D20. Nobody tells you which rule you forgot, but the numbering does.** The client's people named R6 and R8, and never mentioned
R7. Code now sees such a gap and asks for it by name. Then a run missed R12, the last one, which leaves no gap. So it also asks "is
there an R12?" Neither question costs model money. (E010)

**★ D19. A cheap model asks well and loses the checklist.** For a sixth of the price, GLM heard about as much of Halden as Neon
did (16 to 18 of 19 facts, against 17 in Neon's one run). But it dug into a few subjects and never reached others. Once code kept the
list, it heard 15 and 16 of 17 facts from our second invented client, against 13 and 11 before. *So:* the model asks, and code keeps track of what was asked. (E010)

**D18. The same model is sold at half price.** Google sells Neon at $1.50 and $7.50 for work that can wait, against $3 and $15. It
answered every call and was no slower. But our money limit still planned at full price and cut the mold off halfway. *So:* a limit
needs the price of the exact offer, not of the model. (E010)

**D17. Three planted bugs were "caught" by the wrong test.** We expected each bug in the stage runner to break the test written for it.
The planted bugs run four at a time, and one test looked at every container on the machine, so it failed because of another run's
containers. Once that test looked only at its own box, the right tests caught all three. *So:* when a planted bug is caught, read
which test caught it. (`tests/test_stage.py`)

**★ D16. Thinking costs more than reading.** We built a router to make reading cheap. In the first real builds, reading was a few
cents, and Neon's thinking was up to 66% of the bill. One word, `low` in place of `medium`, saved at least a quarter, and the product
still passed every hidden check. *So:* choose how hard a model thinks before choosing which model thinks. (E008)

**★ D15. A careful limit stopped good work.** Our spending limit guessed that the next reply would be as long as the last one. It ended
a build with almost half its money left. *So:* don't guess the size of a reply, limit it. (E008)

**D14. Tests of the parts passed while the whole did not work.** 77 tests were green, and shortening a long conversation did nothing:
Pi looked for our setting under another name. Only a run in the real Pi showed it. (E007)

**★ D13. Free can be the most expensive price.** The free model refused all 31 calls in half an hour. Without a backup, each refusal
would have sent the reading to our dearest model. (E006)

**D12. We were wrong about D11.** Neon reuses prompts by itself. Our setting changes nothing, and it is gone. A few cents of real calls
settled what an evening of reading could not. (E006)

## 14 December 2026

**D11. One missing setting can make the same work cost four times more.** *Wrong: see D12.* We expected the coding agent to reuse Neon's earlier
prompts, as it did with Opus. It never asks for that. With Week 1's token counts, a build would cost $0.56 in place of $0.14. The
setting exists and is now on. Whether it works is tomorrow's first test. (E005)

**★ D10. One model name, 50 offers, prices 30 times apart.** We expected "GLM 5.3" to be one thing with one price. The cheapest
offer asks $0.07 for what the dearest sells at $2.10, and many run a shrunk copy of the model. The free one had been up for 23% of
the last half hour. *So:* we pin the provider, or a result means nothing the next day. (E005)

**★ D9. An agent can fail and still say "success".** We expected a failed model call to end Pi with an error code. The model service
refused the first call, Pi did nothing, and it exited with code 0. *So:* a stage is finished when its last message ended normally
and its commit exists, never because the program ended well. (E004)

**D8. Our router's spending limit does not stop spending.** At the limit it moves to a cheaper model and carries on. In Week 1 that
was right, because the task should finish. As a $1 cap it is wrong. *So:* the cap is in the harness. (E004)

**★ D7. 100% answered, 0% solved.** On our mock shift the harness answered all 50 deliveries in time and solved 0 of 46 tickets,
because there is no app behind it. *So:* "everything answered" is never a result on its own. (E003)

**★ D6. A new rule starts when the client says so, not when our software is ready.** The old version is still healthy after the
change arrives, and it keeps giving yesterday's answer. *So:* tickets opened after a change order wait for the new version. (E003)

**D5. Write "done" after the work, not before.** Our hand-written desk marked a ticket done first. After a crash, the retry would
have reported success with nothing done. (E003)

**★ D4. Our bug test said 28 of 28, and it was empty.** We plant bugs to see whether the tests catch them. Every copy was broken
before any bug went in, so every bug looked caught. An unchanged copy now has to pass first. The honest score was 27 of 28, and it
found a missing test. (The script is gone since 16 December: it took more time than it was worth.)

**D3. Tests that pass the first time prove little.** The first tests all passed. Planted bugs showed they caught 17 of 20.
(Counted during the work. The output was not kept, which is why runs now leave a trace.)

**★ D2. Asking too early can break an address for minutes.** We opened a new public address and looked it up at once. The network
remembered "no such name" and it was still dead 240 seconds later. Waiting 15 seconds first worked 3 times out of 3. (E002)

**D1. Our first "pass" compared nothing with nothing.** A check that two answers were equal passed because both were empty. *So:* a
check must first show that there is something to compare. (E001)

## The pattern

D1, D3, D4, D7 and D9 are one lesson: **a green result can come from nothing having happened.** Before trusting a pass, make the
same check fail on purpose.
