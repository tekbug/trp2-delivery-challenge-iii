# Week 2 plan

Written 14 December 2026, updated 15 December. Times are EAT.

| Due | What |
| --- | --- |
| **Wed 16 Dec, 23:00** | Interim: the Halden Trail run |
| Fri 18 Dec, 09:00 | The new client opens |
| **Sat 19 Dec, 23:00** | Friday run, sandbox run, code |

**What to do next is in [TRACKER.md](TRACKER.md).** This page is the whole week.

**The other documents here:** [UNDERSTANDING.md](UNDERSTANDING.md) says what is asked and what we guess. [DESIGN.md](DESIGN.md) says what we
chose and why. [ARCHITECTURE.md](ARCHITECTURE.md) shows the parts. [FAILURES.md](FAILURES.md) lists what can go wrong.
[DISCOVERY.md](DISCOVERY.md) keeps what surprised us. [ROUTER.md](ROUTER.md) covers the
model router. Each is updated in the same commit as the work that changes it.

## Order of work

Each step ends in something we can run. A step starts only when the one above it passes.

| # | Step | Done when | By |
| --- | --- | --- | --- |
| 0 | Repo, research, E001 | Done on 14 Dec | Mon |
| 0b | The model router, updated and tried on small real builds (E006 to E008) | Done on 15 Dec. Asked for by the user | Tue |
| 1 | Front door with storage and background orders, reached over the relay | Our tests pass (done 14 Dec), then the Sim Hours contract check passes (our mock of it passes; the real one waits for the endpoint to be registered) | Tue midday |
| 2 | Our mock of Sim Hours: people, services, approvals, repeats, 503s, the change order, the scoring | Done on 14 Dec: a right desk passes, and 16 desks with one fault each fail | Mon |
| 3 | Shortest full path: discovery, mold, one builder, gate, release, traffic. Stage runner (3.1), discovery (3.2), product base (3.3), build pipeline (3.4, E011) and Opus judge & release gate (3.5, E012) are done. The full mock shift (3.6) was tried three times and has not passed (E013, E014). Includes F3, F4, F6, F8, F10, F12, F15, F16 and F19 from [FAILURES.md](FAILURES.md) | E1 to E10 correct on our copy, no repeated payment, under $1 | Wed morning |
| 4 | Change while live. Built on 15 Dec, and the first try with real models did not go live (E014) | Tickets opened after the change order wait for the new version, no delivery is lost in the switch, and E1 and E3 follow the new policy | Wed midday |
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

**What is left.** [TRACKER.md](TRACKER.md) has today's figure. On 15 December, 22:00: $2.35 of $9 on the OpenRouter key, which stops working just after midnight on 22 December. Anthropic does not show a
balance to an ordinary key. The user put it at about $3, and $0.52 has been spent since.

**What an order costs.** The two full runs of 15 December cost $0.69 and $0.91: about a quarter at Anthropic for the checks, the rest at
OpenRouter (E013). A real run is two orders, the app and its change. The one on our mock cost $1.24 with the change unfinished (E014). So a real run needs
about $1 at OpenRouter and $0.50 at Anthropic. What is left pays for two. Friday and Saturday need about $3 more. We replay a kept app for a cent wherever that answers the question, and use Sim Hours' metered service whenever an
order offers it.

## Decisions for the user

| # | Question | Recommendation |
| --- | --- | --- |
| D1 | Does Wednesday's app have to be built by the harness? | Yes, with the shortest path, and the model-only version as the fallback |
| D2 | Which coding agent builds? | Pi 1.8.0 in the container, with our updated router for the build stage only. Tested in E007 and E008 |
| D3 | Which public address? | None. Sim Hours opened a relay: we connect to it, and it needs no address (15 December) |
| D4 | Where do the checks live? | Their own private repository, submitted beside this one |
| D5 | Do we build a screen to watch runs? | Not before Friday's run is safe. No rubric row asks for it |
| D6 | Which models? | **Decided by the user, 14 and 15 December:** free GLM 5.3 weaker, Gemini 4 Neon stronger, Claude Opus 5.5 as judge. See [DESIGN.md](DESIGN.md) |

## What only the user can do

1. Done: both model keys are in `.env`. Check the Anthropic balance in its console, because we cannot read it from here.
2. Ask the course team why no Week 2 scenario shows in your account. Ask also which models the metered service offers.
3. Register the harness in Sim Hours under My agents, and put the secret in `.env`. Needed for step 1's contract check. The
   order of steps is in the README.
4. Create a GitHub App so product repositories are made under the harness's own name. Needed for step 3.
5. Mark the run to submit.

## Risks

| Risk | What we do |
| --- | --- |
| Building the change takes longer than the shift (Halden Trail's is about 20 minutes) | Keep rules in one small module, and time step 4 on our copy first |
| Our copy of the world behaves differently from the real one | Treat run 1 as a test of the copy, and fix the copy before run 2 |
| Sim Hours has not opened Week 2 for our account (seen 14 Dec, though the brief says it opened that morning) | Build against the mock, and ask the course team now: Wednesday's run needs the real one |
| The Mac sleeps or the relay drops during a run | Keep it awake and plugged in. The harness connects again by itself |
| Checks and app make the same mistake | Different models, and the ten solved examples as a fixed reference |
| GLM and Neon are not offered in Saturday's sandbox | Roles are filled from the service's own list, and tried once before Saturday |
| Little money left: $4.66 on OpenRouter after Tuesday's tests | $1 per order, recorded answers, the metered service |
| Free GLM is down, as it was on Tuesday night | Paid GLM takes over, at about a cent a build |
| Only one practice client, so the system may fit it too well | No client words allowed in `harness/` (tested), and an invented client before Friday |
