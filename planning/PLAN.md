# Week 2 plan

Written 14 December 2026 and updated the same evening. Times are EAT.

| Due | What |
| --- | --- |
| **Wed 16 Dec, 23:00** | Interim: the Halden Trail run |
| Fri 18 Dec, 09:00 | The new client opens |
| **Sat 19 Dec, 23:00** | Friday run, sandbox run, code |

**The other documents here:** [UNDERSTANDING.md](UNDERSTANDING.md) says what is asked and what we guess. [DESIGN.md](DESIGN.md) says what we
chose and why. [ARCHITECTURE.md](ARCHITECTURE.md) shows the parts. [FAILURES.md](FAILURES.md) lists what can go wrong.
[DISCOVERY.md](DISCOVERY.md) keeps what surprised us. Each is updated in the same commit as the work that changes it.

## Order of work

Each step ends in something we can run. A step starts only when the one above it passes.

| # | Step | Done when | By |
| --- | --- | --- | --- |
| 0 | Repo, research, E001 | Done on 14 Dec | Mon |
| 1 | Front door with storage and background orders | Our tests pass (done 14 Dec), then the Sim Hours contract check passes (our mock of it passes; the real one waits for Sim Hours to open) | Tue midday |
| 2 | Our mock of Sim Hours: people, services, approvals, repeats, 503s, the change order, the scoring | Done on 14 Dec: a right desk passes, and 16 desks with one fault each fail | Mon |
| 3 | Shortest full path: discovery, mold, one builder, gate, release, traffic. Includes F3 to F6, F8, F10 and F12 from [FAILURES.md](FAILURES.md) | E1 to E10 correct on our copy, no repeated payment, under $1 | Wed morning |
| 4 | Change while live | Tickets opened after the change order wait for the new version, no delivery is lost in the switch, and E1 and E3 follow the new policy | Wed midday |
| 5 | Real Halden Trail runs, up to 3 | A run is marked, 3 hours before the deadline | Wed 20:00 |
| 6 | Full stage loop: issues, routing, retries, planted bugs | Each rule has a check, and a record shows which bugs were caught | Thu |
| 7 | A rehearsal with an invented client: no tickets, no refunds, some work on a schedule | The harness builds an app from a request it has never seen, with no change to `harness/` | Thu evening |
| 8 | Friday's client | A run is marked | Fri night |
| 9 | Container for `linux/amd64`, sandbox run | The run closes within its limits | Sat midday |
| 10 | `DESIGN`, `RELEASES`, `RESULTS`, `CLAIMS` | Scripts write every figure from the records | Sat 20:00 |

**If step 3 is late on Wednesday:** a model answers each delivery from the brief, behind the same front door. The interim page
allows this. It costs marks on results, and the record must say that no app was built.

## Money

**$1 per order, set by the user on 14 December and enforced in code.** A run is two orders, the app and its change, so at most $2.

By Week 1's own records, $3.37 of Anthropic and $7.61 of OpenRouter credit remain before the stop limits set then. If every order
used its whole dollar on Anthropic, that is three orders, so one full rehearsal and half of another. So: rehearse with recorded
model answers, try paid builds one at a time, and use Sim Hours' metered service whenever an order offers it.

## Decisions for the user

| # | Question | Recommendation |
| --- | --- | --- |
| D1 | Does Wednesday's app have to be built by the harness? | Yes, with the shortest path, and the model-only version as the fallback |
| D2 | Which coding agent builds? | Pi 1.8.0 in the container, with the Week 1 router for the build stage only. Tested in E004 |
| D3 | Which public address? | Quick tunnel for the contract check and Wednesday, a fixed address for Friday |
| D4 | Where do the checks live? | Their own private repository, submitted beside this one |
| D5 | Do we build a screen to watch runs? | Not before Friday's run is safe. No rubric row asks for it |

## What only the user can do

1. Ask the course team why no Week 2 scenario shows in your account.
2. Register the harness in Sim Hours under My agents, and put the secret in `.env`. Needed for step 1's contract check. The
   order of steps is in the README.
3. Create a GitHub App so product repositories are made under the harness's own name. Needed for step 3.
4. Mark the run to submit.

## Risks

| Risk | What we do |
| --- | --- |
| Building the change takes longer than the shift (Halden Trail's is about 20 minutes) | Keep rules in one small module, and time step 4 on our copy first |
| Our copy of the world behaves differently from the real one | Treat run 1 as a test of the copy, and fix the copy before run 2 |
| Sim Hours has not opened Week 2 for our account (seen 14 Dec, though the brief says it opened that morning) | Build against the mock, and ask the course team now: Wednesday's run needs the real one |
| The Mac sleeps or the tunnel drops during a run | Keep it awake and plugged in; move to a fixed address for Friday |
| A new tunnel name is looked up too early and stays unreachable (E002) | Wait a minute before giving the address to anyone |
| Checks and app make the same mistake | Different models, and the ten solved examples as a fixed reference |
| Little money left | $1 per order, recorded answers, the metered service |
| Only one practice client, so the system may fit it too well | No client words allowed in `harness/` (tested), and an invented client before Friday |
