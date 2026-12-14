# Week 2 plan

Written 14 December 2026, updated 15 December. Times are EAT.

| Due | What |
| --- | --- |
| **Wed 16 Dec, 23:00** | Interim: the Halden Trail run |
| Fri 18 Dec, 09:00 | The new client opens |
| **Sat 19 Dec, 23:00** | Friday run, sandbox run, code |

**The other documents here:** [UNDERSTANDING.md](UNDERSTANDING.md) says what is asked and what we guess. [DESIGN.md](DESIGN.md) says what we
chose and why. [ARCHITECTURE.md](ARCHITECTURE.md) shows the parts. [FAILURES.md](FAILURES.md) lists what can go wrong.
[DISCOVERY.md](DISCOVERY.md) keeps what surprised us. [ROUTER.md](ROUTER.md) covers the model router. Each is updated in the same commit as the work that changes it.

## Tuesday 15 December, in order

| # | What | Why here |
| --- | --- | --- |
| 1 | **Done.** Working keys in `.env` (the user) | Nothing below can start without them |
| 2 | **Done.** Small paid calls to the real models (E006) | They decided what the router needed |
| 2b | **Done.** The router updated and tried on a small real build (E007, E008) | Asked for by the user on 15 December |
| 3 | Stage runner: starts Pi, watches its cost, stops it at its share, judges it by its last message and its commit | F3, F4 and F12. Nothing paid runs without it |
| 4 | Discovery and the mold, on our mock | The builder and the judge both need it |
| 5 | The product base, then one build | The first real app |
| 6 | Opus writes the checks from the conversation, and code runs them as the gate | No release without it |
| 7 | One full shift on the mock | E1 to E10 right, nothing paid twice, under $1 |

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

**What is left.** The OpenRouter key showed $4.66 of its $6 after Tuesday's tests, and it stops working just after midnight on
22 December. Anthropic does not show a balance to an ordinary key. Week 1's records said $3.37 was left there, and we have not
confirmed that.

**What that buys.** A build may use at most $0.50 on OpenRouter and discovery $0.15, so $4.66 covers at least seven orders, or three full
runs. The judge needs about $0.30 an order from Anthropic. We still rehearse with recorded answers, try paid builds one at a time, and use
Sim Hours' metered service whenever an order offers it.

## Decisions for the user

| # | Question | Recommendation |
| --- | --- | --- |
| D1 | Does Wednesday's app have to be built by the harness? | Yes, with the shortest path, and the model-only version as the fallback |
| D2 | Which coding agent builds? | Pi 1.8.0 in the container, with our updated router for the build stage only. Tested in E007 and E008 |
| D3 | Which public address? | Quick tunnel for the contract check and Wednesday, a fixed address for Friday |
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
| The Mac sleeps or the tunnel drops during a run | Keep it awake and plugged in; move to a fixed address for Friday |
| A new tunnel name is looked up too early and stays unreachable (E002) | Wait a minute before giving the address to anyone |
| Checks and app make the same mistake | Different models, and the ten solved examples as a fixed reference |
| GLM and Neon are not offered in Saturday's sandbox | Roles are filled from the service's own list, and tried once before Saturday |
| Little money left: $4.66 on OpenRouter after Tuesday's tests | $1 per order, recorded answers, the metered service |
| Free GLM is down, as it was on Tuesday night | Paid GLM takes over, at about a cent a build |
| Only one practice client, so the system may fit it too well | No client words allowed in `harness/` (tested), and an invented client before Friday |
