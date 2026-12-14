# Experiments

One folder per question: `E<number>-<name>/`, holding the script and the result it wrote. A result is a file the script wrote,
never a number typed by hand. Where a check could pass for the wrong reason, add a control that must fail.

| Id | Question | Answer |
|---|---|---|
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
