# Week 2 plan

Written 14 December 2026. Times are EAT.

| Due | What |
| --- | --- |
| **Wed 16 Dec, 23:00** | Interim: the Halden Trail run |
| Fri 18 Dec, 09:00 | The new client opens |
| **Sat 19 Dec, 23:00** | Friday run, sandbox run, code |

## The design in short

1. **Front door.** One MCP server with the four contract tools. It checks the signature, stores the call and answers.
2. **Discovery.** Asks the client's people, logs every question and answer, and writes the mold: rules, reasons, and defaults
   marked as defaults.
3. **Stages.** Plain code runs plan, build and evaluate in order. Each stage names a coding agent and a model, and writes one
   ledger line.
4. **Examiner and gate.** A different model writes checks from the mold. The gate releases a version only when they pass.
5. **Runtime.** Each version is a process with a health check. The front door sends each delivery to the live one.
6. **Change.** Build, gate, start beside the old version, switch new deliveries, let old ones finish, then report it live.

### Five choices that shape the rest

- **Everything runs in one container from the start.** The sandbox run then repeats Friday's setup instead of being new work.
- **Products start from a common base that the harness owns:** retries, the step record, repeat protection and the world's
  client. Agents write only the client's rules. This is cheaper and safer, and `CLAIMS.md` must say which part is which.
- **A model reads, code decides.** One model call turns a message into typed facts. Amounts, dates and actions are code.
- **Both versions share one product database,** so an approval asked by version 1 can be paid by version 2, once.
- **Builders run as a different system user** that has no permission to read the checks. We keep the refused attempt as proof.

## Order of work

Each step ends in something we can run. A step starts only when the one above it passes.

| # | Step | Done when | By |
| --- | --- | --- | --- |
| 0 | Repo, research, E001 | Done on 14 Dec | Mon |
| 1 | Front door with storage and background orders | Our tests pass (done 14 Dec), then the Sim Hours contract check passes (our mock of it passes; the real one waits for Sim Hours to open) | Tue midday |
| 2 | Our mock of Sim Hours: people, services, approvals, repeats, 503s, the change order, the scoring | Done on 14 Dec: a right desk passes, and 16 desks with one fault each fail | Mon |
| 3 | Shortest full path: discovery, mold, one builder, gate, release, traffic | E1 to E10 correct on our copy, no repeated payment | Wed morning |
| 4 | Change while live | Tickets opened after the change order wait for the new version, no delivery is lost in the switch, and E1 and E3 follow the new policy | Wed midday |
| 5 | Real Halden Trail runs, up to 3 | A run is marked, 3 hours before the deadline | Wed 20:00 |
| 6 | Full stage loop: issues, routing, retries, planted bugs | Each rule has a check, and a record shows which bugs were caught | Thu |
| 7 | A rehearsal with an invented client | The harness builds an app from a request it has never seen | Thu evening |
| 8 | Friday's client | A run is marked | Fri night |
| 9 | Container for `linux/amd64`, sandbox run | The run closes within its limits | Sat midday |
| 10 | `DESIGN`, `RELEASES`, `RESULTS`, `CLAIMS` | Scripts write every figure from the records | Sat 20:00 |

**If step 3 is late on Wednesday:** a model answers each delivery from the brief, behind the same front door. The interim page
allows this. It costs marks on results, and the record must say that no app was built.

## Money

By Week 1's own records, $3.37 of Anthropic and $7.61 of OpenRouter credit remain before the stop limits set then. The plan is a
cap of $2 per order with a kill switch, rehearsals with recorded model answers, and the metered service whenever an order offers
it.

## Decisions for the user

| # | Question | Recommendation |
| --- | --- | --- |
| D1 | Does Wednesday's app have to be built by the harness? | Yes, with the shortest path, and the model-only version as the fallback |
| D2 | Which coding agent builds? | Pi 1.8.0 in the container, with the Week 1 router. Its command, keys and costs are already known |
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
| Little money left | Cap per order, recorded answers, the metered service |
