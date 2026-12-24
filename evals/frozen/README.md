# One fixed comparison across nine document types

The question here is whether the optimized skill costs less while preserving source information. Both arms explicitly invoke reader-doc. Automatic selection is tested separately below. This comparison does not measure the effect of installing the skill versus using a bare model.

## Results

Mean generation cost fell **29.4%** across 18 pairs. All nine type averages fell. Two individual generations cost more, the locker explanation ($0.2219 → $0.2328) and studio announcement ($0.0521 → $0.0526).

| Per document | Before | After | Reduction | Lower in |
|---|---:|---:|---:|---:|
| Generation at list prices | $0.1955 | $0.1381 | 29.4% | 16/18 |
| Generation and separate audit | $0.2258 | $0.1660 | 26.5% | 17/18 |
| All tokens including cache reads | 163,655 | 133,925 | 18.2% | 16/18 |
| Output tokens | 8,606 | 5,110 | 40.6% | 17/18 |
| Generation time | 71.08 s | 59.58 s | 16.2% | 13/18 |

| Type | Before USD | After USD | Cost saved | Checks before | Checks after |
|---|---:|---:|---:|---:|---:|
| deep | 0.4869 | 0.3666 | 24.7% | 10/10 | 10/10 |
| study | 0.3714 | 0.2377 | 36.0% | 10/10 | 10/10 |
| report | 0.1906 | 0.1126 | 40.9% | 10/10 | 10/10 |
| decision | 0.1994 | 0.0975 | 51.1% | 10/10 | 10/10 |
| explain | 0.2282 | 0.1801 | 21.1% | 10/10 | 10/10 |
| howto | 0.0772 | 0.0698 | 9.6% | 10/10 | 10/10 |
| adr | 0.0693 | 0.0581 | 16.0% | 10/10 | 10/10 |
| reference | 0.0832 | 0.0685 | 17.7% | 10/10 | 10/10 |
| message | 0.0532 | 0.0519 | 2.6% | 10/10 | 10/10 |

Both arms passed all 90 model expectations and the selected literal checks, including exact code in four deep dives. Each arm showed a first-screen figure in 10/10 HTML pages. No layout errors were detected. One baseline pagination guide had a small-label phone warning. A separate field in the same audit flagged two baseline concerns and none after. The baseline [proposal](results/preview-1-before/audit.json) assumed monitoring was manual and the [runbook](results/theme-1-before/audit.json) treated an unspecified contact as unassigned.

The CLI reported 47 permission denials before and 32 after. Five of ten after pages replay byte for byte from saved renderer inputs. The generation estimate includes all ten.

| [Overnight incident before](results/night-1-before/doc.html) | [Korean overnight incident after](results/night-1-after/doc.html) |
|---|---|
| ![Original first viewport](night-before.png) | ![Revised first viewport](night-after.png) |

## Method

- **Before** uses [6917b52](https://github.com/raw-anvil/reader-doc/commit/6917b525eca89cda0ae9ad3fffb8bfbc7fb0d532), before the cost work. **After** uses [d04e768](https://github.com/raw-anvil/reader-doc/commit/d04e7689b8e8b9522888110facbe9226bc32d4fe), the reviewed head of PR #7. Its tree matches the [merge](https://github.com/raw-anvil/reader-doc/commit/8a318f702b58968f712ffa38c173ac2881de3cc4).
- [18 new fictional prompts](cases.py) cover two different tasks per type. Each runs once per revision with Claude Code 2.1.358 and `claude-sonnet-5-6`. Only the prompt plus the [same delivery instructions](../formats/collect_docs.py) reach each generator. No rubric, samples or results are copied into its working directory. See [all 36 files and records](results). The English and Korean incident cases deliberately exercise five events and a midnight crossing.
- Four baseline runs for the deep dives and study guides started before the other pairs. Their prompt and revision hashes are checked like every other pair. The four earlier candidate runs used PR #6 before the scope changed. All four were superseded by PR #7 runs regardless of outcome. No outputs were selected by score. The other jobs alternated submission order with up to eight workers. These timings include variable load and caching.
- Matching tool lists and permissions allow the two local renderer commands. Other shell commands may be denied. We keep denials, fallback outputs and post-render edits. Chrome checks run separately on the saved files. A replay means the final HTML exactly matches the local renderer using the saved fragment or JSON. Failure to replay does not establish whether a tool was called.
- All token counts include input, cache creation, cache reads and output. Thinking is included in output. Cost uses the CLI's list-price estimate in USD. The separate audit is included only in the reviewed cost. Neither estimate includes local computing or human time.
- A separate tool-free call to the same model checks each original request against five expectations without seeing a revision label. It gets Markdown or HTML stripped of scripts, styles and comments. Extra concerns are counted separately. A model can miss errors or infer a variant. Literal checks look for selected strings and intact code in deep dives. Browser checks cover desktop light and dark and a phone viewport. These tests do not measure comprehension or establish equivalence across other models or topics.

## Automatic selection

| Expected behavior | Observed reader-doc calls |
|---|---:|
| Original ten positive queries | 28/30 |
| Additional Slack announcement | 3/3 |
| Additional Korean incident | 3/3 |
| Eight negative queries | 3/24 |

Both misses were the informal cache refresh drawing request (1/3). All three false positives were the request to animate use cases (3/3). The original suite classified 16/18 prompts correctly by majority vote, or 18/20 including the two additions. Eight sessions hit the two-turn limit. Explicit invocation remains the reliable way to request a document.

The [selection log](selection.json) includes the original 18 prompts and two additions for Slack and Korean handoffs. Each prompt ran three times with the after revision in fresh directories. Only Skill and Read were available. There was no instruction to invoke the skill. Count an observed reader-doc tool call within two turns, including calls in sessions that reached the turn limit. This measures early routing, not completion. Other built-in skills may compete. It does not measure Codex selection.

## Reproduction

From the repository root, run the offline verifier and summary with Python 3.10 or newer.

```sh
python3 evals/frozen/summary.py
python3 evals/frozen/test_frozen.py
```

A new experiment requires both revisions in the Git history, Claude Code with authentication, Node 22+ and Chrome. **These commands incur charges** for 36 generations, 36 reviews and 60 short selection trials. Use trusted revisions and an isolated environment. Temporary working directories are not sandboxes. Review generated HTML before running Chrome.

```sh
tmp=$(mktemp -d)
python3 evals/frozen/bench.py "$tmp/results"
# Inspect the documents before opening them in Chrome.
python3 evals/frozen/check.py "$tmp/results" --shots "$tmp/shots" --audit
python3 evals/frozen/summary.py "$tmp/results"
python3 evals/frozen/triggers.py "$tmp/selection"
```

Use new directories for a new experiment. The generator skips existing records for the same revision. The checker skips saved reviews and layout checks. The summary rejects a changed prompt, mismatched model or revision, missing pair or modified document.

## Three conditions

[18 additional no-install documents](plain) complete the three-way comparison. The original [36 skill documents](results) remain unchanged. We removed only the explicit invocation sentence and omitted the installation. The task, delivery format, Sonnet version, tool list, shell permissions and scoring stayed fixed. Each plain record has an empty skill call list. The plain batch ran later with six workers, so timing and cache effects can differ. One run per task and arm cannot establish statistical equivalence.

| Mean or count | Plain | Previous | Current |
|---|---:|---:|---:|
| Generation USD | 0.0662 | 0.1955 | 0.1381 |
| Generation plus audit USD | 0.0897 | 0.2258 | 0.1660 |
| Tokens including cache reads | 43,576 | 163,655 | 133,925 |
| Output tokens | 2,710 | 8,606 | 5,110 |
| Seconds | 17.75 | 71.08 | 59.58 |
| Tool denials | 6 | 47 | 32 |
| Content checks | 90/90 | 90/90 | 90/90 |
| First-screen figures | 0/10 | 10/10 | 10/10 |
| Pages with layout errors | 3/10 | 0/10 | 0/10 |

The [pagination guide](plain/pages-1-plain/layout.json), [preview RFC](plain/preview-1-plain/layout.json) and [fare calculation](plain/quote-1-plain/layout.json) overflowed a 390px viewport. A visible figure is a format check, not a measure of diagram correctness. The plain arm passed all selected literal checks. The user-facing cost tradeoff is real.

Run `python3 evals/frozen/three.py` offline. To collect another plain batch, use the following commands in a trusted checkout. Collection and audits incur charges.

```sh
tmp=$(mktemp -d)
python3 evals/frozen/three.py --collect "$tmp/plain"
# Inspect generated HTML first.
python3 evals/frozen/check.py "$tmp/plain" --shots "$tmp/shots" --audit
python3 evals/frozen/three.py --report "$tmp/plain"
```
