<!-- Written by scripts/make_records.py. Change records/ or the harness, not this file. -->
# Results

Every figure is worked out from [ledger/](ledger/) and [deliveries/](deliveries/).

## Halden Trail, the interim run

Run `01a27b6b-e34e-71b9-b248-ccbcce46fe0f`.

### Each stage

| # | Order | Stage | Harness | Model | Outcome | Cost | Minutes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | halden-order-1 | discovery | direct | google/gemini-4-neon | passed | $0.1692 | 3.5 |
| 2 | halden-order-1 | practice | direct | google/gemini-4-neon | failed | ~$0.0100 | 10.5 |
| 3 | halden-order-1 | practice | direct | google/gemini-4-neon | passed | $0.0096 | 1.5 |
| 4 | halden-order-1 | judge | direct | anthropic/claude-opus-5-5 | failed | ~$0.1800 | 5.1 |
| 5 | halden-order-1 | judge | direct | anthropic/claude-opus-5-5 | passed | $0.4396 | 1.2 |
| 6 | halden-order-1 | discovery-corrections | direct | google/gemini-4-neon | passed | ~$0.0840 | 0.0 |
| 7 | halden-order-1 | build | pi-1.8.0 | router/auto | passed | $0.3018 | 3.1 |
| 8 | halden-change-1 | discovery | direct | google/gemini-4-neon | passed | $0.0850 | 1.2 |
| 9 | halden-change-1 | judge | direct | anthropic/claude-opus-5-5 | passed | $0.2736 | 0.8 |
| 10 | halden-change-1 | build | pi-1.8.0 | router/auto | passed | $0.1529 | 1.5 |
| gate-1 | halden-order-1 | gate | direct | z-ai/glm-5.3 | passed | ≥ $0.0086 |  |
| gate-2 | halden-change-1 | gate | direct | google/gemini-4-neon, z-ai/glm-5.3 | passed | ≥ $0.1792 |  |
|  | **All** |  |  |  |  | **$1.8936** | **28.3** |

~ is an upper estimate, ≥ a lower one.

### Each accepted change

| Order | Version | Cost | Minutes from order to live | Stages |
| --- | --- | --- | --- | --- |
| halden-order-1 | 1 | $1.2028 | 17.4 | 8 |
| halden-change-1 | 2 | $0.6908 | 5.3 | 4 |

### Deliveries

| Kind | Version | Deliveries | Not finished | Seconds to the answer (middle, slowest) | Seconds to the end (middle, slowest) | Cost | Cost of each |
| --- | --- | --- | --- | --- | --- | --- | --- |
| approval.decided | 1 | 1 | 0 |  | 5.6, 5.6 | $0.0000 | $0.00000 |
| approval.decided | 2 | 4 | 0 |  | 1.9, 54.5 | $0.0000 | $0.00000 |
| refund.settled | 1 | 11 | 0 |  | 0.0, 0.0 | $0.0000 | $0.00000 |
| refund.settled | 2 | 7 | 0 |  | 0.0, 0.0 | $0.0000 | $0.00000 |
| ticket.created | 1 | 30 | 0 | 18.9, 45.0 | 18.9, 166.6 | $0.0156 | $0.00052 |
| ticket.created | 2 | 17 | 0 | 27.1, 45.0 | 59.7, 450.4 | $0.0110 | $0.00065 |
| **All** |  | 70 | 0 |  |  | **$0.0266** |  |

Each one: [deliveries/01a27b6b-e34e-71b9-b248-ccbcce46fe0f.csv](deliveries/01a27b6b-e34e-71b9-b248-ccbcce46fe0f.csv).

### Hidden checks

| Version | Passed at the last gate | Rules with a check | Rules without one | Checks that move money | Planted bugs caught |
| --- | --- | --- | --- | --- | --- |
| 1 | 7 of 7 | 16 of 21 | M8 (R6 Cap), M13 (R11 Hand to a person), M21 (R11 Hand to a person), M22 (R11 Hand to a person), M23 | 5, 2 times each | 4 of 10 |
| 2 | 16 of 16 | 21 of 21 | none | 12, 2 times each | 6 of 10 |

After the run, [harness/planted.py](harness/planted.py) put one bug at a time into a copy of the client's `rules.py`:

| Version | Was | Planted | Kind | Caught by |
| --- | --- | --- | --- | --- |
| 1 | `APPROVAL_LIMIT_CENTS = 25000` | `APPROVAL_LIMIT_CENTS = 27500` | a wrong number | c6 |
| 1 | `if not lines:` | `if False:` | a rule that never applies | **nothing** |
| 1 | `returned_parts and line.get('parts')` | `returned_parts or line.get('parts')` | 'and' and 'or' mixed up | **nothing** |
| 1 | `remaining <= 0` | `remaining < 0` | a limit that is off by one | **nothing** |
| 1 | `RETURN_WINDOW_DAYS = 30` | `RETURN_WINDOW_DAYS = 33` | a wrong number | c2 |
| 1 | `if error:` | `if False:` | a rule that never applies | c3 |
| 1 | `requested == 'exchange' and exchange_sku` | `requested == 'exchange' or exchange_sku` | 'and' and 'or' mixed up | **nothing** |
| 1 | `days <= RETURN_WINDOW_DAYS` | `days < RETURN_WINDOW_DAYS` | a limit that is off by one | c1 |
| 1 | `DEFECT_WINDOW_DAYS = 365` | `DEFECT_WINDOW_DAYS = 401` | a wrong number | **nothing** |
| 1 | `if any((q in name or name in q or q == sku or (q == lid) for q in queries)):` | `if False:` | a rule that never applies | **nothing** |
| 2 | `APPROVAL_LIMIT_CENTS = 15000` | `APPROVAL_LIMIT_CENTS = 16500` | a wrong number | c6, n5 |
| 2 | `if d.month == 11 and d.day >= 15 or d.month == 12:` | `if False:` | a rule that never applies | n1 |
| 2 | `d.month == 11 and d.day >= 15 or d.month == 12` | `(d.month == 11 and d.day >= 15) and d.month == 12` | 'and' and 'or' mixed up | n1 |
| 2 | `remaining <= 0` | `remaining < 0` | a limit that is off by one | **nothing** |
| 2 | `HOLIDAY_RETURN_WINDOW_DAYS = 45` | `HOLIDAY_RETURN_WINDOW_DAYS = 49` | a wrong number | n2 |
| 2 | `if line.get('final_sale') and (not error):` | `if False:` | a rule that never applies | **nothing** |
| 2 | `d.month == 11 and d.day >= 15` | `d.month == 11 or d.day >= 15` | 'and' and 'or' mixed up | c2, n3, n5 |
| 2 | `days > window_days` | `days >= window_days` | a limit that is off by one | c1, n1 |
| 2 | `MAX_RECENT_RETURNS = 3` | `MAX_RECENT_RETURNS = 4` | a wrong number | **nothing** |
| 2 | `if any((q in name or name in q or q == sku or (q == lid) for q in queries)):` | `if False:` | a rule that never applies | **nothing** |

### Routing changes inside a stage

| Order | Stage | From | To | Why | Before | After |
| --- | --- | --- | --- | --- | --- | --- |
| halden-change-1 | discovery | z-ai/glm-5.3:free | z-ai/glm-5.3 | the service answered 429 | 0 of 2 calls answered, $0.0000, 4 s | 1 of 1 calls answered, $0.0088, 11 s |
| halden-change-1 | discovery | z-ai/glm-5.3 | google/gemini-4-neon | the changed rules | 1 of 1 calls answered, $0.0088, 11 s | 2 of 2 calls answered, $0.0762, 54 s |
| halden-order-1 | discovery | z-ai/glm-5.3:free | z-ai/glm-5.3 | the service answered 429 | 0 of 2 calls answered, $0.0000, 2 s | 4 of 5 calls answered, $0.0449, 82 s |
| halden-order-1 | discovery | z-ai/glm-5.3 | google/gemini-4-neon | the mold | 4 of 5 calls answered, $0.0449, 82 s | 1 of 2 calls answered, $0.1243, 84 s |
| halden-order-1 | build | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 2 s | 4 of 4 calls answered, $0.0325, 14 s |
| halden-order-1 | build | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 4 of 4 calls answered, $0.0325, 14 s | 7 of 7 calls answered, $0.2693, 166 s |
| halden-change-1 | build | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 1 s | 4 of 4 calls answered, $0.0190, 10 s |
| halden-change-1 | build | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 4 of 4 calls answered, $0.0190, 10 s | 5 of 5 calls answered, $0.1340, 75 s |
