# Experiments

One folder per question: `E<number>-<name>/`, holding the script and the result it wrote. A result is a file the script wrote,
never a number typed by hand. Where a check could pass for the wrong reason, add a control that must fail.

| Id | Question | Answer |
| --- | --- | --- |
| [E001](E001-front-door/) | Can one small MCP server meet the contract's transport rules? | Yes, with the five settings below |

## E001: the front door

Run on 14 December 2026 with `mcp` 2.3.0 on Python 3.12, on this machine only. Nothing was called over the internet or by Sim
Hours.

| Tested | Result |
| --- | --- |
| A client on MCP 2026-07-28 and one on 2025-11-25, same server | Both work |
| Missing bearer, missing or wrong signature, changed body, 10-minute-old signature | All refused with 401 |
| A hostname we did not list | Refused with 421, so the public hostname must be listed |
| Every answer is plain JSON, not an event stream | Yes |
| A retry that arrives while the first call is still running | 1 side effect, same answer |
| Control: look for a stored answer, then act | 2 side effects, so the test can fail |
| A tool typed as a bare `dict` | No structured result is sent, only text |

**Settings to keep:** `json_response=True`, `stateless_http=True`, an explicit `allowed_hosts`, a `TypedDict` or model for every
tool's output, and claiming the `request_id` in the database before any work starts.

**The first run misled us.** "Same answer" passed because all three answers were empty: the tool was typed as a bare `dict`. The
script now requires a real answer.

**Not settled:** the 300-second limit on signature age is our guess, because the brief says only "fresh". A crash between
claiming an id and storing its answer would leave a repeat waiting forever; the real front door needs a recovery rule.

**Later the same day:** the front door in `harness/` has that recovery rule: a restart finishes what it had accepted. It also
leaves the hostname check off, because every call is signed and the hostname changes with each tunnel.

## E002: The harness behind a public https address

**Question:** does the real harness process work through a public address, and does a restart keep the address and the order?

Run on 14 December 2026 with `cloudflared` 2026.12.0, a quick tunnel and a throwaway secret. The caller, the world and the harness
were all on this machine, with the calls going out and back through Cloudflare. Sim Hours was not involved. It ran twice with the
same outcome; [result.json](E002-public-address/result.json) holds the second run.

| Tested | Result |
| --- | --- |
| An unsigned call from outside | Refused with 401 |
| Both MCP versions | Both work |
| `submit_order` | Answered in 0.26 s |
| 40 deliveries at once | All answered, the slowest in 0.37 s |
| The harness killed and started again, tunnel left open | Same address, order and first answer kept, a change still goes live |

**The finding that matters: never look up a new tunnel address at once.** The name reaches DNS servers unevenly. A lookup that
came too early got "no such name", and this network then kept that answer.

| First lookup | Result on this network |
| --- | --- |
| At once | Still unreachable 240 s later |
| After 15 s | Worked, 3 times out of 3 |

So open the tunnel, wait a minute, and only then open the address or give it to Sim Hours. Those lookups were done by hand and only
these numbers were kept.

**Not settled:** the stand-in answers at once, so this says nothing about slow deliveries. The caller was on the same machine, so
the times will differ from Sim Hours' own.

## E003: What our harness scores on the mock today

**Question:** with no app built, does the mock say so plainly?

Run on 14 December 2026 against [our own mock](../twin/README.md), with the shift squeezed into 2 minutes. It is not a Sim Hours
result. The harness ran as its own process and released its stand-in, which takes no action.
[result.json](E003-mock-baseline/result.json) has the full score.

| Scored | Result |
| --- | --- |
| Deliveries answered | 50 of 50 |
| Change reported live | Yes |
| Tickets that ended right | **0 of 46** |
| Approvals completed | 0 of 6 |

So the path works and the product does not exist. This is the number to beat.

**What building the mock taught us:**

- **The policy starts when the client says so, not when our software is ready.** Any ticket opened while the change is still being
  built must wait for the new version. Letting the old one answer gives the wrong result. The brief reads this way to us, and the
  mock scores it this way, but only a real run can confirm it.
- **Mark a ticket done after the work, not before.** Our hand-written desk marked it first, so a retry after a crash would have
  reported success with nothing done.

**Not settled:** the mock has not been played at its full 20-minute pace.
