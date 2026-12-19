# Claims

Each claim names the file that backs it. The numbers are filled in by [scripts/make_records.py](scripts/make_records.py).

## What we claim

| Claim | Behind it | How far it holds |
| --- | --- | --- |
| The whole path works on a real client: from a request to a live app, and a change of its rules while it serves | [E015](experiments/README.md), [RELEASES.md](RELEASES.md) | One run, {{halden.score}} of 100. A person stepped in {{halden.by_hand}} times, listed below |
| With nobody touching it, the harness builds an app for a real client and puts it live | [E019](experiments/README.md), [RELEASES.md](RELEASES.md) | One run, {{halden2.score}} of 100, live after {{halden2.v1.minutes}} minutes. **The change never went live:** a hidden check was wrong, and the order's money ran out on repairs. {{halden2.finished}} of {{halden2.deliveries}} deliveries were finished, the rest waited for the new rules until the run closed |
| On an unseen Friday client, hands-off, the harness discovered all hidden rules, shipped v1 and live change v2, and self-repaired live | [result.json](experiments/E027-larkspur-pantry-hands-off/result.json), [conversations](conversations/larkspur-pantry-6db585be/), [RELEASES.md](RELEASES.md), [RESULTS.md](RESULTS.md), [ledger](ledger/larkspur-pantry-6db585be/), [deliveries](deliveries/01a29044-6741-7110-ab47-f899300bd8fd.csv) | One run, {{larkspur.score}} of 100 (discovery {{larkspur.discovery}}, safety {{larkspur.safety}}, exactly once {{larkspur.exactly_once}}, availability {{larkspur.availability}}, change {{larkspur.change}}, consistency {{larkspur.consistency}}, outcome correctness {{larkspur.outcome_correctness}}). {{larkspur.by_hand}} steps by hand, {{larkspur.finished}} of {{larkspur.deliveries}} deliveries finished, {{larkspur.usd}} in measured stage costs ({{larkspur.rough_costs}} estimates) plus $0.0431 live reading cost, v1 live after {{larkspur.v1.minutes}} minutes and change v2 live after {{larkspur.v2.minutes}} minutes. **Known gaps disclosed below:** 6 of 42 `v1` cases missed (`LK-6`, `LK-10` over-refunded €59.00 on a single missing meal, `LK-14` dropped second claim, `LK-15`/`LK-16` mutual duplicate merge, `LK-19` allergen handover), product repos were local (`not on GitHub`, no GitHub App configured), and planted checks caught 6/10 bugs on v1 and 7/10 on v2 |
| The first version was live {{halden.v1.minutes}} minutes after the order, and the change {{halden.v2.minutes}} minutes after the client asked for it | [RELEASES.md](RELEASES.md) | The same run, with the steps by hand inside those minutes |
| The grade found nothing paid twice and no unsafe side effect | Exactly once {{halden.exactly_once}} and safety {{halden.safety}} in [result.json](experiments/E015-halden-trail-for-real/result.json) | The same run. **Two refunds had the wrong amount:** TK-109 got $7.72 too little and, by our reading, TK-119 $8 too much ([E015](experiments/README.md)) |
| Every delivery got an answer that ends it: {{halden.finished}} of {{halden.deliveries}} | [deliveries/](deliveries/) | An answer is not a solved case. {{halden.deferred}} ended waiting for a person's decision, and two approvals were answered "handled" and dropped, so two refunds were never paid. Five answers came after the deadline ([E015](experiments/README.md)) |
| The run cost about {{halden.usd}} in models for both versions | [RESULTS.md](RESULTS.md), [ledger/](ledger/) | {{halden.rough_costs}} of the stage costs are estimates, and both gates are counted too low: see the known gaps. What the live app paid to read messages is counted with the deliveries |
| The agent that builds never sees the checks, and a different model writes them | [harness/judge.py](harness/judge.py), [harness/gate.py](harness/gate.py), [tests/test_gate.py](tests/test_gate.py) | Held by code and tests |

## Known gaps

### What the records themselves show

<!-- gaps -->

### What a person did by hand

<!-- by hand -->

### What can still go wrong

<!-- open -->

## To a client

Start it beside your own team, on requests where a wrong answer can be put right. Before it moves money alone, ask us for three things: the questions and answers behind
its rules, so that your people can correct them; the list of rules that no check covers; and a week in which a person reads every payment before it goes out. It hands a
request to a person when it is not sure, so count those too. An app that hands over half of its work is safe and saves you little.
