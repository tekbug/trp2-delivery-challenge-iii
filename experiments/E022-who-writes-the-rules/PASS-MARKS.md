# Written before anything ran

18 December 2026. The user's proposal: Muse Spark 1.3 asks the client and writes the rules, Gemini Decision 2 checks the rules. Neon still builds and Opus still judges, reading the client's own words.
One try each. If a test fails, that job stays as it is for Friday's run.

**Which real failure would it have prevented?** Two bad rules, both written by Neon: the vague one about merged tickets (E019, `M19`), and the weekly job that did not say what counts (first rehearsal of E021, `M17`).

| Test | Passes when all of this is true | If not |
| --- | --- | --- |
| **1. Spark writes** from the two conversations that Neon had then, up to its first draft | Every numbered rule that Neon wrote is there (R1 to R12, C1 to C12). No sentence that tells the app something is left out. No number that nobody said. What to do with a merged ticket is clear, or it is asked about. What counts in the weekly job is asked about, not guessed | Neon writes |
| **2. Decision 2 checks** all 44 rules of those two sets, with one question that is the same for each | It flags both bad rules at 0.5 or more, and at most 3 of the 42 others | Nobody checks the rules, as today |
| **3. Spark asks and writes** for the ferry company, against the mock | At least 20 of 22 facts, as GLM had. All 12 rules. The weekly job complete. Fewer questions that bring nothing new than GLM's 42 of 49. At most $0.15 and 5 minutes | GLM asks |

Not shown by this: how either does on a client we do not know, and whether the sandbox offers them.

**Added after test 1 had failed, and before this ran:** one more try of test 1 with Spark at high effort, with the same marks. Our harness runs every writer at low effort, and Neon does well there. If Spark passes only at high effort, that is a reason to test it again later, not to use it on Friday.
