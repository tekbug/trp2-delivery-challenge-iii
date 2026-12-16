<!-- Written by scripts/make_records.py. Change records/ or the harness, not this file. -->
# Claims

Each claim names the file that backs it. The numbers are filled in by [scripts/make_records.py](scripts/make_records.py).

## What we claim

| Claim | Behind it | How far it holds |
| --- | --- | --- |
| The whole path works on a real client: from a request to a live app, and a change of its rules while it serves | [E015](experiments/README.md), [RELEASES.md](RELEASES.md) | One run, 93 of 100. A person stepped in 5 times, listed below |
| The first version was live 17 minutes after the order, and the change 5 minutes after the client asked for it | [RELEASES.md](RELEASES.md) | The same run, with the steps by hand inside those minutes |
| The grade found nothing paid twice and no unsafe side effect | Exactly once 100 and safety 100 in [result.json](experiments/E015-halden-trail-for-real/result.json) | The same run. **Two refunds had the wrong amount:** TK-109 got $7.72 too little and, by our reading, TK-119 $8 too much ([E015](experiments/README.md)) |
| Every delivery got an answer that ends it: 70 of 70 | [deliveries/](deliveries/) | An answer is not a solved case. 7 ended waiting for a person's decision, and two approvals were answered "handled" and dropped, so two refunds were never paid. Five answers came after the deadline ([E015](experiments/README.md)) |
| The run cost $1.89 in models for both versions | [RESULTS.md](RESULTS.md), [ledger/](ledger/) | 5 of the stage costs are upper estimates |
| The agent that builds never sees the checks, and a different model writes them | [harness/judge.py](harness/judge.py), [harness/gate.py](harness/gate.py), [tests/test_gate.py](tests/test_gate.py) | Held by code and tests |

## Known gaps

### What the records themselves show

- Version 2 of `halden-trail-386e2164` went live from `ed0c43b`, and no stage in the ledger made that commit.
- Version 1 of `halden-trail-386e2164` went live with rules that no hidden check covers: M8 (R6 Cap), M13 (R11 Hand to a person), M21 (R11 Hand to a person), M22 (R11 Hand to a person), M23.
- The hidden checks of version 1 of `halden-trail-386e2164` missed 6 of 10 bugs planted in its rules: `if not lines:` made `if False:`; `returned_parts and line.get('parts')` made `returned_parts or line.get('parts')`; `remaining <= 0` made `remaining < 0`; `requested == 'exchange' and exchange_sku` made `requested == 'exchange' or exchange_sku`; `DEFECT_WINDOW_DAYS = 365` made `DEFECT_WINDOW_DAYS = 401`; `if any((q in name or name in q or q == sku or (q == lid) for q in queries)):` made `if False:`.
- The hidden checks of version 2 of `halden-trail-386e2164` missed 4 of 10 bugs planted in its rules: `remaining <= 0` made `remaining < 0`; `if line.get('final_sale') and (not error):` made `if False:`; `MAX_RECENT_RETURNS = 3` made `MAX_RECENT_RETURNS = 4`; `if any((q in name or name in q or q == sku or (q == lid) for q in queries)):` made `if False:`.
- 3 of 12 stage costs are upper estimates (stages 2, 4, 6).
- 2 of 12 stage costs are lower estimates (stages gate-1, gate-2). The gate was not counted as a stage then, so what its earlier rounds paid is not known, and it was not held to the limit of $1.

### What a person did by hand

- **Halden Trail, the interim run:** Ran the correction of the rules twice, after it was cut off for lack of money.
- **Halden Trail, the interim run:** Tried 24 calls on the practice copy and added the answers to the samples, because the practice step had tried no action.
- **Halden Trail, the interim run:** Raised the limit of the first order from $1.00 to $1.50, and put the costs of three stages into the ledger.
- **Halden Trail, the interim run:** Loosened a guard in the live version 1 and restarted it. The patched version ran its own 16 tests and not the hidden checks, so version 1 as it ran is not the commit in its release.
- **Halden Trail, the interim run:** Stopped the harness while version 2 was at the gate and took out a change of ours in the shared base that was wrong. That made the commit version 2 went live from. All 16 hidden checks ran on it.

### What can still go wrong

| What goes wrong | What it costs |
| --- | --- |
| **The sandbox's model service offers none of the models we use.** The harness asks it for its list and takes what is there, but a model that is missing has no stand-in of ours | Nothing is built in the sandbox |
| **The finished app runs as our own user.** Its builder never saw the hidden checks or our keys, but its code could read files that we can read. On the Mac and in the sandbox's image alike. None of the released apps imports anything that opens files, the network or other programs | The checks of the next version would prove nothing |
| **A fix round finds no money.** A first app costs about $0.78, so one fix round fits, and no more | The order fails, because nothing goes live with a failed check (the user's decision) |
| **The examiner fails during a change.** The change then fails, because nothing may go live unchecked | Every ticket after the change waits until the shift ends |
| **"Keeping the rest of the kit" is read as missing parts,** and the customer gets 15% too little (TK-109, E015). The builder is now told to name what looks like a fact and is not, and the examiner writes a check for it. Not yet shown with real models | Wrong refunds |
| **The cap hides a fee that was never taken off** when part of the price was given back before (TK-119, E015). Builder and examiner have the rule now, and the mock no longer accepts the wrong amount. Not yet shown with real models | $8 too much for each such refund |
| **The gate passes an app that is wrong where no rule speaks.** 10 of 10 checks, and 5 of 33 tickets wrong, two of them with money (E014). The instructions are corrected, and not yet shown with real models | Wrong payments |
| **GLM answers only 20 calls a minute for a new account.** The gate's readings use that up, and Neon takes over at a higher price | Slower and dearer live answers in a busy shift |
| **The scenario's deadline is shorter than 45 seconds** | Slow deliveries counted as missed |
| **A delivery is still failing after 15 minutes** | It stays stored with its last error, and nobody is told |
| **The builder reads the checks or the practice answers.** Its box holds only the product, the checks lie outside, and the models differ. All three are tested, and nobody has tried to break out of the box | The gate proves nothing |
| **Builder and examiner misread the same rule the same way.** The examiner reads the conversation itself, and still both missed two amounts in E015. In E017 the checks of version 2 missed 4 of 10 bugs planted in the app's rules | A wrong app passes the gate |
| **A customer's message gives the app orders.** The reader frames the text, the judge writes a safety check, and it passed in both runs (E013). The mock's shift with a hidden instruction has not been played with a built app | Money moved against the rules |
| **The change takes longer to build than the shift lasts.** Tried once with real models, and it did not go live (E014). New work waits, so nothing wrong is paid, but nothing is solved either | The points for the change, and every ticket after it |
| **Nobody can stop a run halfway.** Agent stages, discovery, and examiner stop with `var/STOP` (15 Dec). Open: stopping one order, and what happens to live traffic | No kill switch, which the brief asks for |
| **The address changes or the Mac sleeps during a run** | All deliveries missed. One of three runs lost |
| **Our mock is wrong about Sim Hours** where the Halden run showed nothing: another client may use other services or scheduled jobs. Nothing tells us how the sandbox's webhooks, limits and git remote really look: we built them from one page of the brief | We pass at home and fail there |
| **Neon is down.** It is the only model allowed to write, so it has no backup. `BuildPipeline` retries within remaining build budget | The build fails after retries |
| **A first app costs more than its share.** Three first builds cost $0.275, $0.310 and $0.327, and whole orders $0.69 and $0.91 (E011, E013) | The build stops unfinished |

## To a client

Start it beside your own team, on requests where a wrong answer can be put right. Before it moves money alone, ask us for three things: the questions and answers behind
its rules, so that your people can correct them; the list of rules that no check covers; and a week in which a person reads every payment before it goes out. It hands a
request to a person when it is not sure, so count those too. An app that hands over half of its work is safe and saves you little.
