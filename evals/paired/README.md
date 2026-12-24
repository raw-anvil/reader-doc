# What did the extra generation cost buy?

Two fictional engineering handoffs, three repetitions per prompt, with and without reader-doc. **All six skill runs put a figure on the first screen. None of the six baseline runs did.** Both groups passed every configured source check. This sample shows a layout difference at higher cost. It provides no evidence of better factual accuracy or faster reading.

| Metric | Baseline | reader-doc |
|---|---:|---:|
| Original reports | 6 | 6 |
| Confirmed reader-doc calls | 0 | 6 |
| Desktop first screen with a figure | 0/6 | 6/6 |
| Required pattern groups passed | 60/60 | 60/60 |
| Reports free of detected layout errors | 6/6 | 6/6 |
| Text audit categories with no flagged defect | 30/30 | 30/30 |
| Mean generation time | 13.23 s | 45.25 s |
| Mean input tokens outside cache | 4 | 10 |
| Mean cache reads / writes in tokens | 16,033 / 8,021 | 58,082 / 24,046 |
| Mean output tokens | 1,965 | 4,860 |
| Mean generation cost | $0.0533 | $0.1506 |
| Mean local check time | 1.17 s | 1.34 s |
| Mean additional text audit cost | $0.0193 | $0.0226 |
| Mean generation + audit cost | $0.0727 | $0.1732 |

Claude Code 2.1.358 reported list-price estimates in USD. Actual billing depends on the account. Cache state and four concurrent jobs can affect both time and cost. Local compute is excluded from dollar estimates. Use the baseline for inexpensive text when a figure adds little. Inspect the outputs before deciding whether a diagram is worth the additional cost.

## Read every original

| Prompt and checks | Repeat 1 | Repeat 2 | Repeat 3 |
|---|---|---|---|
| [Login](cases/login.txt) · [rules](cases/login.json) | [baseline](results/reports/login-1-without.html) / [skill](results/reports/login-1-with.html) | [baseline](results/reports/login-2-without.html) / [skill](results/reports/login-2-with.html) | [baseline](results/reports/login-3-without.html) / [skill](results/reports/login-3-with.html) |
| [Export](cases/export.txt) · [rules](cases/export.json) | [baseline](results/reports/export-1-without.html) / [skill](results/reports/export-1-with.html) | [baseline](results/reports/export-2-without.html) / [skill](results/reports/export-2-with.html) | [baseline](results/reports/export-3-without.html) / [skill](results/reports/export-3-with.html) |

[Run records](results/runs.json) · [Meaning checks](results/audits.json) · [Recalculate means](summary.py)

Each pair received identical user input in separate temporary directories with the same model, tools and project-only settings. The enabled sessions loaded the [published skill instructions at a305598](https://github.com/raw-anvil/reader-doc/tree/a3055983ff74a18aa5cc32a50a01357f59600a7c) and read the report outline. The source checks and revised skill instructions in this PR came after generation. No repairs were applied to the measured reports.

## What each check can miss

1. [Pattern checks](../../scripts/facts.py) run ten reviewer-defined claim groups per case against parsed text. Every required regular expression must match and no forbidden expression may match. They exclude head, template, script and style content. They can miss swapped timestamps, hidden text, paraphrases and contradictions. Rules were developed alongside the runs. This is a regression set, not a held-out benchmark.
2. [Browser checks](../../scripts/check.mjs) inspect desktop light and dark views plus phone width. A figure in the first viewport says nothing about whether its arrows make sense.
3. [Text audit](audit.py) gives the full prompt and extracted report text to a fresh, tool-free session without the variant label. It checks quantities, event/time associations, causality, uncertainty and action ownership. A blank value means no issue was flagged. The judge uses the same model family, can infer style and may share the writer’s mistakes. It cannot evaluate visual meaning.

The [pilot audit](results/pilot.json) dropped the prompt’s first line. Three outputs were flagged for calling the incidents fictional even though the omitted line said exactly that. We restored the full input and reran all twelve reviews. The table uses the corrected pass. Pilot cost was $0.2645 extra.

## Check and repair a draft

Use trusted local HTML and trusted rule files. Chrome renders the supplied document. The default command makes no model calls and exits nonzero on a failing check. Use a fresh destination for every run.

```sh
python3 scripts/review.py evals/paired/broken.html evals/paired/cases/login.json /tmp/reader-review
```

For an optional paid revision, the following sends the notes, HTML and detected problems to Claude. Only use material you can share with the model. The model has no tools. Each revision is saved separately and fully rechecked. Warnings remain for visual inspection. The loop stops on success or at the chosen limit (maximum three). Inspect the output before sharing.

```sh
python3 scripts/review.py evals/paired/broken.html evals/paired/cases/login.json /tmp/reader-repair \
  --source evals/paired/cases/login.txt --repairs 2
```

In a separate fault-injection test, the [damaged draft](broken.html) reported 83% instead of 38%, reversed payment impact and contained an unfinished placeholder. [One revision](results/repair/revision-1.html) corrected all three. The [log](results/repair/review.json) records 16.5 s and $0.0208 for that revision. A single successful repair does not establish a general success rate.

## Reproduce

From the repository root, use Python 3.10+, Node.js 22+ and Chrome. Offline regression tests use the saved revision in place of a model call.

```sh
python3 evals/paired/test_checks.py
python3 evals/paired/summary.py
```

For fresh results use an authenticated Claude CLI with access to claude-sonnet-5-6. Collection and audit call the model and can incur charges. Run in an isolated environment. Review generated HTML before rendering. To measure the original revision, run these scripts against the runtime files from the linked commit. Otherwise the collector uses the current checkout.

```sh
out=$(mktemp -d)
python3 evals/paired/collect.py "$out/reports"
python3 evals/paired/score.py "$out/reports" "$out/runs.json"
python3 evals/paired/audit.py "$out/reports" "$out/reviews"
python3 - "$out" <<'PY'
import json, sys
from pathlib import Path
folder = Path(sys.argv[1])
reviews = [json.loads(p.read_text()) for p in sorted((folder / "reviews").glob("*.json"))]
(folder / "audits.json").write_text(json.dumps(reviews, indent=2))
PY
python3 evals/paired/summary.py "$out"
```

Check invocation records before interpreting a new run. The prompt alone cannot guarantee skill use.
