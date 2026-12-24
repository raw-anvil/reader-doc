# Does progressive disclosure help readers?

[Compare the two revisions](https://raw-anvil.github.io/reader-doc/#kafka/deep) or [take the voluntary reading test](https://raw-anvil.github.io/reader-doc/study.html). The demo starts with two skill revisions. Its second mode and the timed test use the archived no-skill baseline and the new revision. Human sessions have a separate dataset for this version.

## Results

| Default view | Previous words | Progressive words | Previous correct | Progressive correct |
|---|---:|---:|---:|---:|
| Five explanations | 3,784 | 4,146 (+9.6%) | 47/50 | 47/50 |
| Five deep dives | 9,261 | 6,898 (−25.5%) | 49/50 | 46/50 |
| Combined | 13,045 | 11,044 (−15.3%) | 96/100 | 93/100 |

| All evidence open | Previous words | Progressive words | Previous correct | Progressive correct |
|---|---:|---:|---:|---:|
| Five explanations | 3,784 | 5,017 | 47/50 | 47/50 |
| Five deep dives | 9,330 | 9,573 | 50/50 | 48/50 |
| Combined | 13,114 | 14,590 | 97/100 | 95/100 |

The default path shortened in all five deep dives. Across all ten prompts, the previous outputs contained one closed section and the progressive outputs contained 44. The new documents contained more total text. Mean generation cost rose from $0.305 to $0.363, mean output tokens from 13,885 to 17,550 and mean duration from 88.4 to 106.3 seconds.

In the [Spring deep dive](results/spring-deep-1-after/doc.html), the default reader abstained on the missing event type and listener method. Both answers were in folded code and the full reader found them. Some errors also occurred with the evidence visible. The [Kafka full reader](answers/full/kafka-deep-1-after.json) quoted the correct delay for attempt zero but chose the wrong option. All correct answers had a matching quote. These observations do not establish an improvement in accuracy.

## Method

- Generated 20 fresh HTML files with Claude Sonnet 5.6. Each of [five pinned files](../source-lab/projects.json) supplied an explanation and a maintainer deep dive. Each pair used the same [prompt builder](../source-lab/run.py), file bytes, tools and isolated settings. Both arms invoked reader-doc. The [previous revision](https://github.com/raw-anvil/reader-doc/commit/ce9cc1e1f16d7b12a094e0f052f94d9d7a7d9d42) and [progressive revision](https://github.com/raw-anvil/reader-doc/commit/2a5bf29bd8e23100926bb96c80efa17911b4b518) are pinned in the runner.
- Counted whitespace-separated strings in the main content, including code and diagram labels. The default view includes summaries and excludes the bodies of closed details. Full text includes both. These are whole-page text measures, independent of screen size.
- Claude Haiku 5.5 answered the [same ten questions](../reader/quiz.txt) separately on each text version, without tools, source files, answer keys or condition labels. Each correct answer is worth one point. Abstentions count as incorrect. The [grading code](../reader/reader.py) also checks whether a supporting quote occurs verbatim. Matching text alone cannot prove support.
- [Recorded HTML and usage](results) and [reader responses](answers) are unedited model outputs. Review generated HTML before opening it. Demo previews remove scripts and external links. See [upstream notices](../source-lab/licenses) for quoted code.

The first two React deep dives produced no document after trying to download the local input. Two previous-skill deep dives (Spring and Kafka) lacked the required source Read. We reran those four conditions with identical inputs. Only complete runs with a recorded source Read are included.

One generation per prompt and revision cannot isolate the effect of folding from differences in writing. Even two independent readings of identical text can score differently. A text-only model cannot measure visual scanning, time saved or human understanding. Generation costs use CLI list prices for included runs only. Timings include contention from concurrent sessions.

## Reproduction

From the repository root, run `python3 evals/disclosure/measure.py` to check prompt and output hashes, source reads, reader inputs, grading and the published bundle. Run `python3 evals/human/build.py --check` to verify the timed test uses the same previews. With playwright-core available and CHROME_PATH set to the executable, run `node evals/disclosure/browser.cjs` to test page width and opening disclosures.

Fresh collection requires the pinned Git history and paid Claude Code access. Use a disposable checkout, move the existing results and answers aside and run the commands below. Inspect HTML before previewing. Retry missing records with the same command. Archive any run without a recorded source Read before retrying. Do not select by score.

```sh
python3 evals/disclosure/generate.py evals/disclosure/results
python3 evals/disclosure/measure.py --collect
python3 evals/disclosure/measure.py --write
```

Changing the published pages also requires a [new timed study version](../human/README.md).

## Share a comparison

Choose the baseline, project and document type, then select **Share link** and **Copy**. For example, [Kafka with the previous skill](https://raw-anvil.github.io/reader-doc/#kafka/deep) and [Kafka without the skill](https://raw-anvil.github.io/reader-doc/#kafka/deep/plain) have different URLs. Both compare against the same progressive page. The link omits query parameters and does not capture scroll position or opened evidence.

On revision 9939742, refreshing reset all ten no-skill selections to the previous skill. The same Chrome test restored 10/20 pairs before and 20/20 after the change. The test checks the selected HTML link after reload, mobile sharing, browser history and query removal.

To reproduce, serve docs locally with `python3 -m http.server 8563 --bind 127.0.0.1 -d docs`. Run `node evals/disclosure/links.cjs` with playwright-core available and CHROME_PATH set to the browser executable. Pass a different local base URL as the first argument to test another checkout.
