# Cost of an incident handoff

Both versions used reader-doc. We compared [the previous revision](https://github.com/raw-anvil/reader-doc/commit/6917b525eca89cda0ae9ad3fffb8bfbc7fb0d532) with a local renderer for English, four-event, same-day incident handoffs. The model still decides what to say. A standard-library Python script supplies the HTML, CSS, accessible SVG and elapsed times. It escapes text, checks ordering and refuses to overwrite an existing file.

| CSV export, first repeat | |
|---|---|
| [Previous HTML](results/pages/export-1-before.html) | [Compact HTML](results/pages/export-1-after.html) |
| ![Previous first viewport](results/export-1-before-light-first.png) | ![Compact first viewport](results/export-1-after-light-first.png) |

## Measurements

[Login](../paired/cases/login.txt) and [CSV export](../paired/cases/export.txt) each ran three times per revision with Claude Code 2.1.358 and `claude-sonnet-5-6`. Each run used a fresh directory, the same prompt and tool permissions, and one observed reader-doc invocation. Four workers ran concurrently, reversing submission order on repeat two. All twelve outputs are included. All six compact files replay byte for byte from their saved JSON.

| Per-generation mean | Previous | Compact |
|---|---:|---:|
| Uncached input tokens | 15 | 18 |
| Cache writes | 26,647 | 13,675 |
| Cache reads | 123,378 | 117,475 |
| Output tokens | 7,456 | 2,532 |
| Total tokens | 157,496 | 133,699 |
| Generation USD | 0.1935 | 0.0918 |
| Generation + separate text audit USD | 0.2154 | 0.1125 |
| Generation seconds | 44.52 | 20.59 |

Totals use unrounded counts and include repeated reads. Thinking is already in output. Generation cost fell in 6/6 pairs and total tokens fell in 5/6. Login repeat two used 140,354 tokens versus 133,192 previously. Costs use CLI list-price estimates. Subscription charges, local compute and human review are excluded. Cache reuse, concurrent load and permissions can affect results. Only the renderer command was preapproved for shell use. The CLI recorded 17 permission denials before and 16 after. We retained these runs and checked every saved page separately without repairs.

## Quality checks

| Check | Previous | Compact |
|---|---:|---:|
| Source patterns passed | 60/60 | 60/60 |
| Visible figure on first desktop screen | 6/6 | 6/6 |
| Pages free of layout errors across light, dark and phone | 5/6 | 6/6 |
| Text audit categories without flags | 30/30 | 30/30 |
| Original timeline rules passed | 21/24 | 21/24 |
| Original claim bindings passed | 23/24 | 19/24 |

Login repeat three previously had overlapping replacement and recovery labels. A separate tool-free call to the same model reviewed numbers, timeline, cause, unknowns and actions without arm labels. It can share the generator's blind spots. No reader study was run. Two fictional incidents cannot establish equivalent quality or savings across document types.

### Inspecting the unmatched claims

The original rules were kept unchanged. Comparison against the notes found these facts present in the reports.

| File in [pages](results/pages) | Evidence missed by the original rules |
|---|---|
| export-2-before | The summary gives failure onset at 14:10 and full recovery at 14:40. |
| export-3-before | The diagram pairs “Failures began” with 14:10. |
| login-1-before | The report identifies login failures and says “The expired certificate caused the failures”. |
| export-1/2/3-after | All three diagrams say “Exports began failing” at 14:10 without the CSV prefix. |
| export-1-after | “Failed export attempts: 72 of 900 (8%).” covers all three quantities. |
| export-2-after | “Hypothesis only: database pool exhaustion.” preserves uncertainty. |
| login-3-after | “Login failure rate: peak 38%, usual 0.2%” preserves the peak. |

[Additional regression tests](test_cost.py) cover the compact phrasings and deliberately alter quantities, time and certainty. These tests were written after inspection and do not contribute to the table.

## Reproduce from the repository root

Inspect [generation records](results/runs.json), [audit records](results/audits.json) and [all inputs and outputs](results/pages). Verify digests, replay the compact renderer and summarize locally without model calls.

```sh
python3 evals/cost/summary.py
python3 evals/cost/test_cost.py
```

A fresh experiment requires an authenticated Claude Code CLI, Python 3, Node.js and Chrome. It makes **12 paid generations and 12 paid audits**. Use trusted skill revisions and inspect generated files before opening them in the browser checker. Model output and cache state will vary.

```sh
tmp=$(mktemp -d)
mkdir "$tmp/before"
git archive 6917b525eca89cda0ae9ad3fffb8bfbc7fb0d532 | tar -x -C "$tmp/before"
python3 evals/cost/run.py "$tmp/before" . "$tmp/pages"
# Inspect the generated HTML before continuing.
python3 evals/cost/evaluate.py "$tmp/pages" "$tmp/runs.json"
python3 evals/paired/audit.py "$tmp/pages" "$tmp/judgments"
python3 - "$tmp" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
rows = [json.loads(p.read_text()) for p in sorted((root / "judgments").glob("*.json"))]
(root / "audits.json").write_text(json.dumps(rows, indent=2) + "\n")
PY
python3 evals/cost/summary.py "$tmp"
```
