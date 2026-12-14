# Traces

What happened in each run, kept so that any number or claim can be followed back. One JSON line per event, in order, never edited.

| Folder | What |
| --- | --- |
| `live/<product>.jsonl` | Runs against the real Sim Hours |
| `mock/<run>/` | Runs against our own mock: the harness's trace, and `report.json` with the score. **Not Sim Hours results** |

The builds of E008 keep their traces beside their results, in `experiments/E008-small-real-build/runs/<build>/`.

Tokens and keys are replaced with `[hidden]` before a line is written. To read one:

```bash
.venv/bin/python -c "import json,sys; [print(e['at'][11:19], e['event'], e.get('request_id') or e.get('state') or e.get('stage') or '') for e in map(json.loads, open(sys.argv[1]))]" traces/mock/<run>/harness-<product>.jsonl
```

A mock report holds the practice client's right answers, so no builder agent may read this folder.
