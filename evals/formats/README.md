# Cost and quality across eight document types

This experiment compares two versions of reader-doc. The [incident experiment](../cost/README.md) has different prompts and is excluded. Here the baseline is [the merge of PR #5](https://github.com/raw-anvil/reader-doc/commit/abb8a8b86f071e4652f5d98df5838c276bb45bb2).

## What changed

For an English explanation, proposal, deep dive or study guide, the agent can write just the contents of the main element. [page.py](../../scripts/page.py) inserts the existing stylesheet and navigation, generates optional SVG rows and refuses to overwrite a file. It expects trusted HTML. Escape source excerpts before embedding them. Use the full workflow if the shell is unavailable or the layout needs customization.

For an ADR, runbook, reference or team message, the agent can write Markdown directly from the short instructions in [SKILL.md](../../SKILL.md). The full outlines remain available for revisions and unusual requests. The message case tests Slack, not pull requests or email.

## Results

The [initial comparison](results) includes 16 baseline documents and 16 first-pass documents. It reduced mean generation cost by **11.8%**. We then repeated both runs of four types after reviewing defects or cost increases. The [eight follow-ups](followup) replace both first-pass samples for each changed type in the revised column. This is a development result on known prompts across incremental revisions, not a fresh test of the final commit. All 40 generations and their audits are retained.

| Document | Previous USD | First pass USD | With revisions USD | Cost saved | Total tokens saved | Checks before → revised |
|---|---:|---:|---:|---:|---:|---:|
| Explanation | 0.2512 | 0.1862 | 0.1862 | 25.9% | 9.9% | 10/10 → 10/10 |
| Proposal | 0.2920 | 0.2014 | 0.1480 | 49.3% | 38.8% | 10/10 → 10/10 |
| Deep dive | 0.6267 | 0.5896 | 0.4260 | 32.0% | 0.6% | 9/10 → 8/10 |
| Study guide | 0.6288 | 0.6335 | 0.3993 | 36.5% | 22.1% | 10/10 → 10/10 |
| Runbook | 0.0886 | 0.0716 | 0.0716 | 19.1% | 35.2% | 9/10 → 10/10 |
| ADR | 0.0820 | 0.0669 | 0.0669 | 18.4% | 22.2% | 9/10 → 10/10 |
| Reference | 0.1142 | 0.0855 | 0.0882 | 22.8% | 27.8% | 10/10 → 10/10 |
| Message | 0.0608 | 0.0557 | 0.0557 | 8.4% | 40.0% | 10/10 → 10/10 |
| All types | 0.2680 | 0.2363 | 0.1802 | 32.8% | 20.8% | 77/80 → 78/80 |

| Measure | Previous | First pass | With revisions |
|---|---:|---:|---:|
| Mean tokens including cache reads | 183,324 | 180,945 | 145,119 |
| Mean output tokens | 13,809 | 11,715 | 8,000 |
| Mean generation seconds | 79.60 | 68.00 | 50.46 |
| Mean USD including text audit | 0.3141 | 0.2782 | 0.2216 |
| Model expectations passed | 77/80 | 79/80 | 78/80 |
| Documents with additional model concerns | 4/16 | 4/16 | 0/16 |
| Deterministic spot checks passed | 14/16 | 14/16 | 16/16 |
| HTML pages with a first-screen figure | 8/8 | 8/8 | 8/8 |
| HTML pages with layout errors | 4/8 | 1/8 | 0/8 |
| HTML pages reproduced from fragments | 0/8 | 3/8 | 7/8 |
| Permission denials | 40 | 38 | 30 |

### What needed another pass?

- **Deep dives** inserted annotations inside copied code. We moved line notes outside code and asked for one trace and a scenario table. Both revised excerpts match the supplied function exactly. Both raw reviews flagged an empty contents panel because the text audit strips the navigation script. The screenshots show the populated panel in [repeat one](deep-after.png) and [repeat two](deep-after-2.png). We kept the scores unchanged.
- **Study guides** spent more on generation in the first pass. One tree diagram conflicted with its leaf labels. We asked for one worked example across chapters and a simpler architecture diagram.
- **Proposals** reopened a measured cause as an unknown. **References** contradicted their own table about where a retry rule was described. The revised instructions distinguish measured facts from open questions and source fields from explanatory notes.
- The [first revised-set explanation](results/explain-1-after/doc.html) did not replay from its saved fragment. Its actual cost and browser results remain in the comparison.

| [Deep dive before](results/deep-1-before/doc.html) | [Deep dive after](followup/deep-1-after/doc.html) |
|---|---|
| ![Before, first viewport](deep-before.png) | ![After, first viewport](deep-after.png) |

## How to read the evidence

Each of the eight non-incident [cases](../evals.json) ran twice per revision. We used Claude Code 2.1.358 with `claude-sonnet-5-6`, a fresh working directory and the same prompt suffix, tools and permissions for each pair. Every record includes one reader-doc invocation. The baseline batch started first. The two batches overlapped, each with four workers, and the candidate started with Markdown. Execution order, caching and service load may affect token counts and latency. Only the exact page assembly command had shell preapproval. The generation environment limited in-session checking. We inspected saved outputs separately and kept fallbacks and defects.

- **Cost** uses CLI list prices for generation, including tool turns. The summary also reports generation plus the separate audit. Local compute, subscription billing and human review are excluded. Token totals add input, cache writes, cache reads and output. Thinking is already counted in output.
- **Content** uses a separate tool-free call to the same model per file. It receives the source request, the five existing expectations and the document without revision labels, scripts or CSS. Each blank check means no defect flagged. Additional concerns are tracked separately. The judge can miss mistakes or flag valid choices. It sees markup and can infer style. These scores are distinct from the screenshot-based comparison in the parent evaluation guide.
- **Spot checks** test exact code for the deep dive, ordered command substrings for the runbook, collapsed answers for the study guide and selected literals for other formats. [See the predicates](evidence.py). These checks do not prove that relationships or causal claims are correct.
- **Layout** checks light, dark and phone views in Chrome. The figure metric measures the first desktop viewport. Markdown stays in its native text form. A byte match between a saved fragment rendered locally and the final HTML is reported separately from skill invocation.

One prompt and two samples per type give a regression sample, not a general quality guarantee. No reader task time was measured.

## Reproduce

From the repository root, verify the saved outputs, model IDs, audit links and renderer replays without making model calls.

```sh
python3 evals/formats/summary.py
python3 evals/formats/test_page.py
```

A new collection makes **32 paid generation calls and 32 paid reviews**. Use an authenticated Claude Code CLI, Python 3.10+, Node 22+ and Chrome. Use trusted revisions in an isolated environment. A temporary directory is not a sandbox. Review HTML before running the browser checker.

```sh
tmp=$(mktemp -d)
mkdir "$tmp/base"
git archive abb8a8b86f071e4652f5d98df5838c276bb45bb2 | tar -x -C "$tmp/base"
python3 evals/formats/collect_docs.py "$tmp/base" . "$tmp/results" --arms before &
before=$!
python3 evals/formats/collect_docs.py "$tmp/base" . "$tmp/results" --arms after \
  --only message adr reference howto study deep explain decision
wait "$before"
# Inspect the generated documents before continuing.
python3 evals/formats/inspect_docs.py "$tmp/results" --shots "$tmp/shots" --audit
python3 evals/formats/summary.py "$tmp/results"
```

The collector refuses to overwrite a run. The audit command skips existing audit files. Always use a fresh directory for a new experiment.

### Recorded revisions

To replay the development sequence, use the collector from this checkout and extract each candidate into a separate directory with `git archive`. The initial batch used `dde2f3a`. The follow-up batches used `58a85dc` for deep, `2e303ae` for study and `7de4b46` for decision and reference. Run the collector for each with `--arms after --only TYPE` into a common fresh followup folder. Inspect and audit that folder as above. Pass the original results folder and the followup folder as the two arguments to `summary.py`. These eight additional generations and audits incur charges. The commands above instead compare the current checkout directly with the baseline.

A final adjustment wraps unusually wide lane labels. It preserves byte-for-byte replay for the recorded matches.
