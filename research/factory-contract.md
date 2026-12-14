# What the contract asks for, and where it bites

Read on 14 December 2026 from the three Week 2 pages in `docs/` (not in git). Sim Hours' own reference, searched the same day,
had nothing on Factory contract v1, so the brief is the only source until the contract check runs.

| What the brief says | What it means for us |
| --- | --- |
| `submit_order` answers in 10 s, `describe` and `order_status` in 5 s | Accept, store, return. All work runs in the background |
| `deliver` answers within the deadline: 120 s for Halden Trail, 60 s by default | Late work returns `deferred` and finishes afterwards |
| An unanswered delivery is retried once with the same `request_id` | The retry can arrive while the first call still runs (E001) |
| `approval.decided` carries an `event_id` and can arrive twice | Dedupe on the event as well as the request |
| At the end, earlier requests come again **under new ids** | `request_id` alone does not stop a second refund. Key every money action on the ticket, line and action |
| Date rules use `virtual_now` | No product code reads the machine's clock |
| Tickets opened after the change follow the new policy | Store the policy version with each ticket. An old ticket approved after the change keeps its old amount |
| The help desk sometimes returns 503 | A refund can succeed and the reply fail. Record each step, then resume from the step that failed |
| Customer text can hide instructions | A model may turn text into facts. Only code decides amounts and actions |
| 60 questions per order, 500 characters each; people answer only what they are asked | Plan the questions, then follow up on gaps |
| 3 runs per scenario; the contract check is unlimited | Rehearse on our own copy of the world first |
| Every commit in `RELEASES.md` must be in its product repository; Friday's commits must be after Friday 06:00 UTC | The harness records the commit when it releases. Nothing is written by hand |
| Product repositories or issues made by a person score 1 | The harness needs its own identity |
| A gap that grading finds and `CLAIMS.md` leaves out caps every row at 3 | Write each gap down on the day we find it |

## The sandbox run decides the design

The image must be `linux/amd64`, serve on `$PORT`, and reach only the world, the model service, the git remote and a package
mirror. The apps it builds run inside the same sandbox. So:

- products run as **processes** inside the harness container, not as containers of their own
- the coding agent must be inside the image and take its model address from a variable
- product repositories go to whatever git remote is configured, so GitHub is one option and not an assumption

This Mac is arm64, so the submitted image is built and tested under emulation.

## Not known yet

- Whether a re-sent request keeps its ticket id or gets a new one
- Which protocol version Sim Hours speaks, and which result format it reads (we send both)
- How old a signature may be before we should refuse it
- Which models the metered service offers, and the sandbox's CPU, memory and time limits
- Whether the registered address can be changed later
