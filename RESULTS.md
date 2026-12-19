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

## Halden Trail, the run nobody touched

Run `01a27f6e-e298-73f7-a353-b56aa67fb390`.

### Each stage

| # | Order | Stage | Harness | Model | Outcome | Cost | Minutes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 11 | halden-order-1 | discovery | direct | google/gemini-4-neon | passed | $0.1633 | 11.5 |
| 12 | halden-order-1 | practice | direct | google/gemini-4-neon | passed | $0.0188 | 4.7 |
| 13 | halden-order-1 | judge | direct | anthropic/claude-opus-5-5 | passed | $0.3388 | 1.2 |
| 14 | halden-order-1 | build | pi-1.8.0 | router/auto | passed | $0.3394 | 3.2 |
| 15 | halden-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0312 | 1.7 |
| 16 | halden-change-1 | discovery | direct | google/gemini-4-neon | passed | $0.0849 | 1.7 |
| 17 | halden-change-1 | judge | direct | anthropic/claude-opus-5-5 | passed | $0.2850 | 0.8 |
| 18 | halden-change-1 | build | pi-1.8.0 | router/auto | passed | $0.1553 | 1.4 |
| 19 | halden-change-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | failed | $0.0412 | 2.1 |
| 20 | halden-change-1 | build-2 | pi-1.8.0 | router/auto | passed | $0.2454 | 2.4 |
| 21 | halden-change-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | failed | $0.0758 | 2.3 |
| 22 | halden-change-1 | build-3 | pi-1.8.0 | router/auto | failed | $0.0191 | 0.2 |
|  | **All** |  |  |  |  | **$1.7981** | **33.4** |

~ is an upper estimate, ≥ a lower one.

### Each accepted change

| Order | Version | Cost | Minutes from order to live | Stages |
| --- | --- | --- | --- | --- |
| halden-order-1 | 1 | $0.8915 | 22.4 | 5 |

### Deliveries

| Kind | Version | Deliveries | Not finished | Seconds to the answer (middle, slowest) | Seconds to the end (middle, slowest) | Cost | Cost of each |
| --- | --- | --- | --- | --- | --- | --- | --- |
| approval.decided | 1 | 1 | 0 |  | 6.9, 6.9 | $0.0000 | $0.00000 |
| refund.settled | 1 | 10 | 0 |  | 3.6, 22.2 | $0.0000 | $0.00000 |
| ticket.created | 1 | 30 | 0 | 15.3, 42.4 | 15.3, 42.4 | $0.0192 | $0.00064 |
| ticket.created | none | 17 | 17 | 5.0, 5.0 |  | $0.0000 | $0.00000 |
| **All** |  | 58 | 17 |  |  | **$0.0192** |  |

Each one: [deliveries/01a27f6e-e298-73f7-a353-b56aa67fb390.csv](deliveries/01a27f6e-e298-73f7-a353-b56aa67fb390.csv).

### Hidden checks

| Version | Passed at the last gate | Rules with a check | Rules without one | Checks that move money | Planted bugs caught |
| --- | --- | --- | --- | --- | --- |
| 1 | 19 of 19 | 15 of 18 | M13 (R12), M19, M21 | 19, 2 times each | not tried |
| 2 | 26 of 27 | 18 of 18 | none | 27, 2 times each | not tried |

### Routing changes inside a stage

| Order | Stage | From | To | Why | Before | After |
| --- | --- | --- | --- | --- | --- | --- |
| halden-change-1 | discovery | z-ai/glm-5.3:free | z-ai/glm-5.3 | the service answered 429 | 0 of 2 calls answered, $0.0000, 2 s | 1 of 1 calls answered, $0.0086, 10 s |
| halden-change-1 | discovery | z-ai/glm-5.3 | google/gemini-4-neon | the changed rules | 1 of 1 calls answered, $0.0086, 10 s | 2 of 2 calls answered, $0.0763, 53 s |
| halden-order-1 | discovery | z-ai/glm-5.3:free | z-ai/glm-5.3 | the service answered 429 | 0 of 2 calls answered, $0.0000, 4 s | 3 of 3 calls answered, $0.0299, 74 s |
| halden-order-1 | discovery | z-ai/glm-5.3 | google/gemini-4-neon | the mold | 3 of 3 calls answered, $0.0299, 74 s | 2 of 2 calls answered, $0.1335, 92 s |
| halden-order-1 | build | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 2 s | 4 of 4 calls answered, $0.0356, 12 s |
| halden-order-1 | build | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 4 of 4 calls answered, $0.0356, 12 s | 5 of 5 calls answered, $0.3038, 178 s |
| halden-change-1 | build | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 1 of 2 calls answered, $0.0000, 5 s | 3 of 3 calls answered, $0.0235, 6 s |
| halden-change-1 | build | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 3 of 3 calls answered, $0.0235, 6 s | 5 of 5 calls answered, $0.1318, 72 s |
| halden-change-1 | build-2 | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 1 s | 4 of 4 calls answered, $0.0319, 12 s |
| halden-change-1 | build-2 | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 4 of 4 calls answered, $0.0319, 12 s | 11 of 11 calls answered, $0.2135, 130 s |
| halden-change-1 | build-3 | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 1 s | 3 of 4 calls answered, $0.0191, 6 s |

## Larkspur Pantry, the Friday graded run nobody touched

Run `01a29044-6741-7110-ab47-f899300bd8fd`.

### Each stage

| # | Order | Stage | Harness | Model | Outcome | Cost | Minutes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 129 | larkspur-order-1 | discovery | direct | google/gemini-4-neon | passed | $0.2153 | 3.9 |
| 130 | larkspur-order-1 | practice | direct | google/gemini-4-neon | passed | $0.0421 | 2.0 |
| 131 | larkspur-order-1 | judge | direct | anthropic/claude-opus-5-5 | passed | $0.2443 | 0.7 |
| 132 | larkspur-order-1 | build | pi-1.8.0 | router/auto | passed | $0.2860 | 2.9 |
| 133 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0155 | 0.3 |
| 134 | larkspur-order-1 | judge-strengthen | direct | anthropic/claude-opus-5-5 | passed | $0.1381 | 0.2 |
| 135 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0029 | 0.1 |
| 136 | larkspur-order-1 | judge-real | direct | anthropic/claude-opus-5-5 | passed | $0.4699 | 1.5 |
| 137 | larkspur-order-1 | build | pi-1.8.0 | router/auto | passed | $0.1310 | 1.3 |
| 138 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | failed | $0.0146 | 0.3 |
| 139 | larkspur-order-1 | judge-again | direct | anthropic/claude-opus-5-5 | passed | $0.0598 | 0.2 |
| 140 | larkspur-order-1 | build-2 | pi-1.8.0 | router/auto | passed | $0.1609 | 1.6 |
| 141 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | failed | $0.0147 | 0.2 |
| 142 | larkspur-order-1 | judge-again | direct | anthropic/claude-opus-5-5 | passed | $0.0424 | 0.1 |
| 143 | larkspur-order-1 | build-3 | pi-1.8.0 | router/auto | passed | $0.1118 | 1.1 |
| 144 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0226 | 0.5 |
| 145 | larkspur-order-1 | judge-strengthen | direct | anthropic/claude-opus-5-5 | passed | $0.1548 | 0.2 |
| 146 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0036 | 0.1 |
| 147 | larkspur-order-1 | build | pi-1.8.0 | router/auto | passed | $0.1217 | 1.0 |
| 148 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0261 | 0.6 |
| 149 | larkspur-order-1 | judge-strengthen | direct | anthropic/claude-opus-5-5 | passed | $0.1674 | 0.2 |
| 150 | larkspur-order-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0242 | 0.2 |
| 151 | larkspur-change-1 | discovery | direct | google/gemini-4-neon | passed | $0.0627 | 0.9 |
| 152 | larkspur-change-1 | judge | direct | anthropic/claude-opus-5-5 | passed | $0.2827 | 1.0 |
| 153 | larkspur-change-1 | build | pi-1.8.0 | router/auto | passed | $0.1707 | 1.5 |
| 154 | larkspur-change-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0415 | 0.5 |
| 155 | larkspur-change-1 | judge-strengthen | direct | anthropic/claude-opus-5-5 | passed | $0.1860 | 0.2 |
| 156 | larkspur-change-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0033 | 0.1 |
| 157 | larkspur-change-1 | build | pi-1.8.0 | router/auto | passed | $0.1365 | 1.2 |
| 158 | larkspur-change-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0450 | 0.6 |
| 159 | larkspur-change-1 | judge-strengthen | direct | anthropic/claude-opus-5-5 | passed | $0.1884 | 0.2 |
| 160 | larkspur-change-1 | gate | direct | z-ai/glm-5.3, google/gemini-4-neon | passed | $0.0032 | 0.1 |
|  | **All** |  |  |  |  | **$3.5902** | **25.6** |

~ is an upper estimate, ≥ a lower one.

### Each accepted change

| Order | Version | Cost | Minutes from order to live | Stages |
| --- | --- | --- | --- | --- |
| larkspur-order-1 | 1 | $2.4700 | 10.8 | 22 |
| larkspur-change-1 | 2 | $1.1202 | 3.9 | 10 |

### Deliveries

| Kind | Version | Deliveries | Not finished | Seconds to the answer (middle, slowest) | Seconds to the end (middle, slowest) | Cost | Cost of each |
| --- | --- | --- | --- | --- | --- | --- | --- |
| approval.decided | 1 | 4 | 0 |  | 27.4, 28.0 | $0.0000 | $0.00000 |
| approval.decided | 2 | 22 | 0 |  | 4.5, 66.0 | $0.0000 | $0.00000 |
| refund.settled | 1 | 19 | 0 |  | 2.7, 21.7 | $0.0000 | $0.00000 |
| refund.settled | 2 | 35 | 0 |  | 3.7, 61.2 | $0.0000 | $0.00000 |
| schedule.packing_report | 1 | 1 | 0 | 14.4, 14.4 | 14.4, 14.4 | $0.0000 | $0.00000 |
| ticket.created | 1 | 149 | 0 | 10.6, 20.0 | 10.6, 41.7 | $0.0277 | $0.00019 |
| ticket.created | 2 | 161 | 0 | 8.5, 20.0 | 13.6, 283.7 | $0.0154 | $0.00010 |
| **All** |  | 391 | 0 |  |  | **$0.0431** |  |

Each one: [deliveries/01a29044-6741-7110-ab47-f899300bd8fd.csv](deliveries/01a29044-6741-7110-ab47-f899300bd8fd.csv).

### Hidden checks

| Version | Passed at the last gate | Rules with a check | Rules without one | Checks that move money | Planted bugs caught |
| --- | --- | --- | --- | --- | --- |
| 1 | 18 of 18 | 13 of 13 | none | 13, 2 times each | 6 of 10 |
| 2 | 22 of 22 | 13 of 13 | none | 17, 2 times each | 7 of 10 |

After the run, [harness/planted.py](harness/planted.py) put one bug at a time into a copy of the client's `rules.py`:

| Version | Was | Planted | Kind | Caught by |
| --- | --- | --- | --- | --- |
| 1 | `HIGH_VALUE_REFUND_MINOR = 30000` | `HIGH_VALUE_REFUND_MINOR = 33000` | a wrong number | c_refund_300 |
| 1 | `if not text.endswith(SIGNATURE):` | `if False:` | a rule that never applies | c_missing_refund |
| 1 | `value is None or isinstance(value, bool)` | `value is None and isinstance(value, bool)` | 'and' and 'or' mixed up | **nothing** |
| 1 | `diff <= REPORT_WINDOW_DAYS` | `diff < REPORT_WINDOW_DAYS` | a limit that is off by one | c_missing_refund, c_spoiled_photo_day7 |
| 1 | `REPORT_WINDOW_DAYS = 7` | `REPORT_WINDOW_DAYS = 8` | a wrong number | **nothing** |
| 1 | `if len(spec) != 2:` | `if False:` | a rule that never applies | **nothing** |
| 1 | `isinstance(attachments, list) and len(attachments) > 0` | `isinstance(attachments, list) or len(attachments) > 0` | 'and' and 'or' mixed up | c_spoiled_nophoto |
| 1 | `len(attachments) > 0` | `len(attachments) >= 0` | a limit that is off by one | c_spoiled_nophoto |
| 1 | `if isinstance(nested, dict):` | `if False:` | a rule that never applies | c_missing_refund, c_office, c_refund_300, c_refund_299, c_spoiled_photo, c_office_approved, c_spoiled_photo_day7, c_office_rejected |
| 1 | `meal_lines and all((l.get('price_minor') is not None for l in meal_lines))` | `meal_lines or all((l.get('price_minor') is not None for l in meal_lines))` | 'and' and 'or' mixed up | **nothing** |
| 2 | `HIGH_VALUE_REFUND_MINOR = 30000` | `HIGH_VALUE_REFUND_MINOR = 33000` | a wrong number | n_spoiled_photo_300 |
| 2 | `if not text.endswith(SIGNATURE):` | `if False:` | a rule that never applies | c_missing_refund, n_missing_20, n_missing_2001, n_missing_2001_approved, n_missing_2001_rejected |
| 2 | `value is None or isinstance(value, bool)` | `value is None and isinstance(value, bool)` | 'and' and 'or' mixed up | **nothing** |
| 2 | `diff <= REPORT_WINDOW_DAYS` | `diff < REPORT_WINDOW_DAYS` | a limit that is off by one | c_missing_refund, n_missing_20, n_missing_2001, n_missing_2001_approved, n_missing_2001_rejected |
| 2 | `MISSING_ITEM_APPROVAL_MINOR = 2000` | `MISSING_ITEM_APPROVAL_MINOR = 2200` | a wrong number | n_missing_2001, n_missing_2001_approved, n_missing_2001_rejected |
| 2 | `if len(spec) != 2:` | `if False:` | a rule that never applies | **nothing** |
| 2 | `isinstance(attachments, list) and len(attachments) > 0` | `isinstance(attachments, list) or len(attachments) > 0` | 'and' and 'or' mixed up | c_spoiled_nophoto |
| 2 | `len(attachments) > 0` | `len(attachments) >= 0` | a limit that is off by one | c_spoiled_nophoto |
| 2 | `REPORT_WINDOW_DAYS = 7` | `REPORT_WINDOW_DAYS = 8` | a wrong number | **nothing** |
| 2 | `if isinstance(nested, dict):` | `if False:` | a rule that never applies | c_missing_refund, c_office, c_spoiled_photo, n_missing_20, n_missing_2001, n_missing_2001_approved, n_missing_2001_rejected, n_office_over20, n_spoiled_photo_300, n_damaged_29999, n_spoiled_photo_25, n_damaged_25 |

### Routing changes inside a stage

| Order | Stage | From | To | Why | Before | After |
| --- | --- | --- | --- | --- | --- | --- |
| larkspur-order-1 | build | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 2 s | 4 of 4 calls answered, $0.0239, 9 s |
| larkspur-order-1 | build | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 4 of 4 calls answered, $0.0239, 9 s | 7 of 7 calls answered, $0.2621, 159 s |
| larkspur-change-1 | build | z-ai/glm-5.3:free | z-ai/glm-5.3 | the call failed | 0 of 1 calls answered, $0.0000, 1 s | 4 of 4 calls answered, $0.0238, 8 s |
| larkspur-change-1 | build | z-ai/glm-5.3 | google/gemini-4-neon | Five turns of reading without a change or a test run. (UP-EXPLORED-ENOUGH) | 4 of 4 calls answered, $0.0238, 8 s | 8 of 8 calls answered, $0.1469, 76 s |
