# Comparing skill revisions

Use a trusted checkout, Python 3.10+, Git, tar, an authenticated Claude CLI, Node.js 22+ and Chrome. These optional evaluations call a model and can incur charges. The generator can run shell commands and write files. Use an isolated environment with no sensitive files. Review prompts and revisions first. Temporary directories are not a sandbox.

Run from this directory. Use a fresh output directory outside the checkout.

```sh
OUT=$(mktemp -d)
python3 run.py make --ref main --out "$OUT/old"
python3 run.py make --ref WORK --out "$OUT/new"
python3 run.py judge "$OUT/old" "$OUT/new" --out "$OUT/judge.json"
python3 run.py show "$OUT/judge.json"
python3 run.py triggers --ref WORK --out "$OUT/triggers" --runs 3
```

WORK includes uncommitted edits. For a quick trial add `--only explain --runs 1` to both make commands. Use `--model` to select an available model. Default concurrency is four jobs. The trigger test optionally accepts `--peers PATH` to include other skill descriptions. Only use public or approved descriptions.

- [Nine fictional cases](evals.json) cover the outlines without prompting for figures. Keep existing prompts fixed. Add a fresh ID after tuning repeatedly on a case.
- [Trigger tests](triggers.json) contain ten positive and eight negative examples. Run them after description edits.
- [The rubric](judge.md) scores first screen, figure, readability, accuracy and rendering from one to five. The judge sees screenshots for HTML and evaluates both presentation orders.
- [The checker](../scripts/check.mjs) separately measures overflow, clipping and collisions.

With two samples and four judgments per type, treat differences within half a point as noise. Inspect wins, reported problems and screenshots for losing cases. Reject regressions in accuracy. Change one group of rules at a time and keep test scenarios out of examples. Record reasons, scores and regressions in CHANGELOG.md. Compare scores only for the same language and prompts.
