# What we discovered

New and surprising things only, newest first. Each has what we expected, what happened, and why it matters. The full runs are in
[experiments/](../experiments/README.md). The stand-up slides and interview notes are taken from here, so add an entry the day it
happens. ★ marks the ones worth telling people.

## 15 December 2026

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
found a missing test. (`scripts/plant_bugs.py`)

**D3. Tests that pass the first time prove little.** The first tests all passed. Planted bugs showed they caught 17 of 20.
(Counted during the work. The output was not kept, which is why runs now leave a trace.)

**★ D2. Asking too early can break an address for minutes.** We opened a new public address and looked it up at once. The network
remembered "no such name" and it was still dead 240 seconds later. Waiting 15 seconds first worked 3 times out of 3. (E002)

**D1. Our first "pass" compared nothing with nothing.** A check that two answers were equal passed because both were empty. *So:* a
check must first show that there is something to compare. (E001)

## The pattern

D1, D3, D4, D7 and D9 are one lesson: **a green result can come from nothing having happened.** Before trusting a pass, make the
same check fail on purpose.
