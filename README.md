# reader-doc

A skill for **Claude Code and Codex** that turns engineering notes into visual explanations, incident reports and runbooks.

[**Try the live comparison**](https://raw-anvil.github.io/reader-doc/) · [Why use it?](#why-use-reader-doc) · [Compare outputs](examples/README.md) · [Install](#install) · [Try the example](#try-the-example) · [Document types](#document-types) · [Checks](https://github.com/raw-anvil/reader-doc/actions/workflows/check.yml)

[**Take the timed reading test**](https://raw-anvil.github.io/reader-doc/study.html) · Compare your time and accuracy with and without the skill in eight questions.

[**Compare progressive disclosure**](https://raw-anvil.github.io/reader-doc/#kafka/deep) · [Compare against no skill](https://raw-anvil.github.io/reader-doc/#kafka/deep/plain) · Follow a worked example and unfold the code behind each outcome. In [ten fresh pairs](evals/disclosure/README.md), default text fell 25.5% for deep dives and grew 9.6% for explanations. Model quiz scores fell from 96/100 to 93/100 before expansion. Mean generation cost rose from $0.305 to $0.363.

**See it on real code.** [Explore 20 source-based walkthroughs](evals/source-lab/README.md) for React, Spring Framework, Kafka, FastAPI and Axios.

[Compare four p-limit walkthroughs](examples/p-limit/README.md) covering a rejected task, a waiting queue and the difference between a newcomer’s explanation and a maintainer’s deep dive.

## Why use reader-doc?

**How long did login take to recover after the fix?** One report gives you two timestamps, 09:58 and 10:05. The other says **7 minutes**. Now imagine every engineer, support lead and incident reviewer asking that same question.

Use reader-doc when several people need to make a decision from the same notes. It gives your agent a reusable outline for each audience, so you can ask for an incident report, a runbook or a support update without writing a formatting brief each time.

### Same model, same prompt, different reports

We gave Claude Sonnet 5.6 the [same five on-call notes and instructions](examples/html-prompt.txt) in two fresh sessions. Only one had access to reader-doc. Claude invoked the skill in that session. These are screenshots of the unedited HTML files.

| Without reader-doc | With reader-doc |
|---|---|
| [![Status, event table and impact table](examples/screenshots/without.png)](examples/screenshots/without.png) | [![Headline, four impact metrics and a visual timeline](examples/screenshots/report.png)](examples/screenshots/report.png) |
| [Open the original HTML](examples/without.html) | [Open the original HTML](examples/report.html) |

### What work is left for the reader?

We checked where the answer appears, which calculations the reader has to do, and whether the output separates facts from proposed actions. You can check each row against the files above and the [two Slack messages](examples/README.md#support-message).

| Reader’s task | Without reader-doc | With reader-doc | Why it matters |
|---|---|---|---|
| Brief the incident lead | Recovery time in the status box, duration in the summary | **45 minutes** and **recovered at 10:05** in the title | The headline alone answers both questions. |
| Review the response | **1 of 4** elapsed times stated | **4 of 4** stated alongside the timeline | Three fewer time differences to calculate by hand. |
| Explain the 38% peak | The impact table lists the peak and unknown user count. | The opening metrics put **38%** next to **unknown users affected**. | Both preserve the uncertainty. The second puts it up front. |
| Plan a follow-up | Assign an owner and set a deadline. | Three proposed tasks cover expiry, prevention and user counts. Owners and dates remain open. | The team can review specific proposals without mistaking them for commitments. |
| Reply to a customer | The Slack opening says the incident is resolved. Payment status comes later. | The first line gives recovery time and confirms payments were unaffected. | Support can reuse the opening line. |

**How we counted.** We looked for four elapsed times stated in minutes, excluding the overall incident duration. Both reports gave onset to alert (12 min). Only the second also gave alert to diagnosis (10 min), alert to replacement (26 min) and replacement to recovery (7 min). These intervals overlap.

**When to skip it.** For a quick personal lookup, the shorter baseline may be enough. In this [recorded run](examples/runs.json), Claude Code took **13.5 seconds** to generate the baseline report and **27.4 seconds** with the skill. This comparison measures what the documents contain. We haven’t measured human reading time or established an average speedup.

[Compare the full reports and Slack messages](examples/README.md) · [Inspect the run records](examples/runs.json)

## Did another model understand the documents better?

We found no accuracy gain. Given the text of 20 open-source walkthroughs, a separate model answered 98/100 questions correctly without the skill and 96/100 with it. It could not see the spatial layout. [Inspect all questions, answers and evidence](evals/reader/README.md).

## When does the skill help?

We ran 18 tasks with the same Claude Sonnet model across three conditions. The plain arm omitted the skill instruction. Source expectations were identical.

| Across nine types | No skill | Earlier skill | Current skill |
|---|---:|---:|---:|
| Content checks passed | 90/90 | 90/90 | 90/90 |
| HTML pages with a visible first-screen figure | 0/10 | 10/10 | 10/10 |
| HTML pages without layout errors | 7/10 | 10/10 | 10/10 |
| Mean generation USD | $0.0662 | $0.1955 | $0.1381 |
| Mean generation plus text review USD | $0.0897 | $0.2258 | $0.1660 |
| Mean generation time | 17.75 s | 71.08 s | 59.58 s |

The plain model was faster and cheaper. The current skill delivered consistent visual summaries and avoided three phone overflows in this sample. We found no gain on the 90 content checks. [Compare all 54 documents and the measurement limits](evals/frozen/README.md#three-conditions).

## Does the current version cost less?

We compared two fixed versions on **18 new prompts across all nine types**, including a Korean incident that crossed midnight. Both versions invoked reader-doc with Claude Sonnet 5.6.

| Mean per document | Before optimization | Current | Reduction |
|---|---:|---:|---:|
| Generation USD | $0.1955 | $0.1381 | 29.4% |
| Generation plus audit USD | $0.2258 | $0.1660 | 26.5% |
| Total tokens including cache reads | 163,655 | 133,925 | 18.2% |
| Output tokens | 8,606 | 5,110 | 40.6% |
| Generation time | 71.08 s | 59.58 s | 16.2% |

Cost fell on 16/18 tasks. Both versions passed 90/90 content checks and showed a figure on all ten HTML first screens. Two prompts per type give limited coverage. The same model reviewed the documents, and reader comprehension remains unmeasured.

**Will it activate automatically?** Without explicit instructions, Claude Code invoked reader-doc on 34/36 intended requests and 3/24 negative trials. It missed two informal drawing requests and picked up three animation requests. Use `/reader-doc` in Claude Code when you need consistent selection.

[See every prompt, all 36 documents, per-type costs and 60 selection trials](evals/frozen/README.md)

## Is the extra cost worth it?

Before adding the compact renderer, we repeated two incident prompts three times each with Claude Sonnet 5.6. Each pair used the same input. All twelve reports are available for review.

| Observed result | Without | With reader-doc |
|---|---:|---:|
| First screen includes a figure | 0/6 | 6/6 |
| Source pattern checks passed | 60/60 | 60/60 |
| Text audit categories with no issue flagged | 30/30 | 30/30 |
| Mean generation time | 13.23 s | 45.25 s |
| Mean generation plus model review, USD | $0.0727 | $0.1732 |

The extra cost bought consistent visual summaries in this sample. Both groups preserved the checked facts equally well. We haven’t tested how quickly readers answer questions.

[Inspect all 12 reports, token counts, review costs and limitations](evals/paired/README.md) · [See a failed check and automatic repair](evals/paired/README.md#check-and-repair-a-draft)

**What if the alert and recovery times are reversed?** We tested all 72 two-time swaps across these 12 reports. The original patterns missed every swap. [Optional timeline rules](evals/paired/README.md#can-a-report-contain-every-timestamp-and-still-be-wrong) caught all 72 and accepted the 12 originals. These are targeted regression tests on known layouts.

**Can the same words tell the wrong story?** A measured 12 ms cache lookup and an estimated 80 ms database read can trade places without losing a single number. [Source bindings](evals/paired/README.md#check-which-claim-a-value-belongs-to) check the target, the direction of a causal statement and whether a claim is tentative or confirmed.

### Measure reader outcomes

[Try the developer test](https://raw-anvil.github.io/reader-doc/study.html) before opening the examples. Read two different projects at the same depth, then compare your elapsed time and correct answers. Opt in after both rounds to contribute directly to the [live developer comparison](https://raw-anvil.github.io/reader-doc/#community). For private team analysis, you can still load exported results locally. The [study guide](evals/human/README.md) explains assignment, scoring and limitations.

[Run the offline reader study](evals/study/README.md) to measure answer accuracy, support decisions and task time across the twelve reports. No participant results are available yet.

### What does local rendering save?

The original four-event benchmark below used English reports. The current renderer supports English and Korean, two or more events and explicit day offsets. The first and last events define elapsed time, which can differ from customer impact. Dots are proportional to elapsed minutes. Phones show the same times and gaps in a table.

Try a [Korean overnight example](examples/overnight.json) from a checkout with `python3 scripts/incident.py examples/overnight.json night.html`. Use `"lang": "ko"` for Korean. Keep all times in one time zone. After midnight use `+1 00:15`, then `+2 01:00` for the following day. Unmarked backward times are rejected to avoid silently changing chronology.

In a separate run, both versions invoked reader-doc on the same six tasks (two prompts, three repeats each).

| Mean per report | Previous skill | Compact path | Reduction |
|---|---:|---:|---:|
| Total tokens including cache reads | 157,496 | 133,699 | 15.1% |
| Output tokens | 7,456 | 2,532 | 66.0% |
| Generation at list prices | $0.1935 | $0.0918 | 52.6% |
| Generation plus text audit | $0.2154 | $0.1125 | 47.8% |
| Generation time | 44.52 s | 20.59 s | 53.8% |

Both versions passed 60/60 source checks and showed a figure on all six first screens. Layout errors affected one previous report and zero compact reports. The original relationship rules matched fewer phrasings (23/24 → 19/24). [Inspect the misses, screenshots, raw reports and reproduction steps](evals/cost/README.md). These results cover only the two incident prompts.

### How about the other eight types?

We ran the same eight prompts twice per revision and kept the original 32 documents. The first pass saved **11.8%** in average generation cost. After eight follow-up runs on four revised types, the combined estimate was **32.8%**. HTML can reuse the page template locally. Standard Markdown requests can skip additional outline reads.

| Per document or sample | Previous | First pass | With targeted revisions |
|---|---:|---:|---:|
| Generation USD | $0.2680 | $0.2363 | $0.1802 |
| Tokens including cache reads | 183,324 | 180,945 | 145,119 |
| Output tokens | 13,809 | 11,715 | 8,000 |
| Source expectations passed in text review | 77/80 | 79/80 | 78/80 |
| HTML pages free of layout errors | 4/8 | 7/8 | 8/8 |

These are development results from known prompts. The revised column combines multiple revisions. [See all eight types, screenshots, raw outputs and two disputed contents checks](evals/formats/README.md).

## Install

### Skills CLI (Claude Code and Codex)

With Node.js and npm available, install reader-doc for both agents:

```sh
npx skills add raw-anvil/reader-doc --skill reader-doc -a claude-code codex
```

This installs to the current project. Add `-g` for a personal installation available across projects, or specify only one agent with `-a claude-code` or `-a codex`. Open a new agent session after installation. Python 3 is needed for the local HTML renderers.

If you already installed reader-doc with `install.sh`, keep using that installation or remove its links before switching methods to avoid conflicting copies. For Skills CLI installations, update using `npx skills update`.

### Manual installation

On macOS or Linux, these commands install personal links for both tools. Open a new session afterward.

```sh
git clone https://github.com/raw-anvil/reader-doc.git
cd reader-doc
sh install.sh both
```

For a single project, use the following command in place of the last line. Replace the example path with the existing project directory. Keep the reader-doc checkout separate.

```sh
sh install.sh both --project "/path/to/my project"
```

This creates links under the selected project's `.claude/skills`, `.codex/skills` and `.agents/skills`. Use `claude` or `codex` in place of `both` to select one tool. Project mode rejects symbolic links in the tool and skills directories to avoid writing outside the project. The new links point to your local checkout by absolute path. Keep them out of shared commits.

<details>
<summary>Install for one tool, check paths or update</summary>

| Tool | Command | Personal skill location |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `sh install.sh claude` | `~/.claude/skills/reader-doc` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `sh install.sh codex` | `~/.codex/skills/reader-doc` and `~/.agents/skills/reader-doc` for discovery |

Keep the checkout in place. The installer uses symbolic links and stops on conflicting installations. To update, run `git pull --ff-only` in the checkout.

</details>

## Try the example

From the checkout, give Claude Code the [fictional on-call notes](examples/notes.md).

```text
/reader-doc Turn examples/notes.md into a one-page HTML incident report.
Show the impact window and call out what we still don’t know.
```

Now give Codex the same notes for a different reader. Either tool can do both tasks.

```text
$reader-doc Write a Slack update from examples/notes.md for support.
Lead with what customers can do now. Keep it under 60 words.
```

For the exact inputs used in the comparison, see the [HTML prompt](examples/html-prompt.txt) and [Slack prompt](examples/slack-prompt.txt).

## How it works

1. **Choose the reader’s task.** Someone approving a change needs trade-offs. The person rolling it back needs commands and success checks.
2. **Trace one real example.** Follow the same request, order or timestamp through the explanation. Separate confirmed facts from estimates.
3. **Draw the part that’s hard to follow.** Pick a [diagram pattern](diagrams.md), then use prose for limits and exceptions.
4. **Check the page.** Review the result in light mode, dark mode and a phone-sized viewport.

<details>
<summary>Browse the seven diagram patterns</summary>

| Reader question | Example |
|---|---|
| What changes if we defer email? | [Before and after](templates/figures/before-after.svg) |
| What runs on a schedule? | [Swimlanes](templates/figures/lanes.svg) |
| What happens when a service times out? | [Sequence](templates/figures/sequence.svg) |
| When did customers feel the impact? | [Incident timeline](templates/figures/incident.svg) |
| Which options fit the budget? | [Comparison](templates/figures/options.svg) |
| When can an order be canceled? | [State transitions](templates/figures/states.svg) |
| How do posts link to authors? | [Data relationships](templates/figures/data.svg) |

</details>

## Document types

| Reader needs to… | What they get |
|---|---|
| [Understand a system](types/explain.md) | One example with setup, automation and failure paths |
| [Assess an incident](types/report.md) | Impact window, known causes, open questions and owners |
| [Approve a proposal](types/decision.md) | Options on the same scale, trade-offs and rollback |
| [Explore internals](types/deep.md) | A navigable walkthrough with exact code, state changes and edge cases |
| [Study a topic](types/study.md) | Worked examples, layer diagrams and recall questions |
| [Revisit a decision](types/adr.md) | Constraints, rejected options and reasons to reconsider |
| [Run a procedure](types/howto.md) | Commands, success checks and recovery steps |
| [Look up a value](types/reference.md) | Field meanings, defaults and source links |
| [Respond quickly](types/message.md) | A Slack, email or PR draft that opens with the ask |

## Check the result

The [HTML template](templates/page.html) works offline with inline SVG, light and dark themes and mobile layouts. For Markdown, Obsidian and Notion, see [format guidance](media.md).

With Node.js 22+ and Chrome or Chromium, check a trusted local HTML file and inspect the screenshots. Set `CHROME_PATH` if your browser lives elsewhere.

```sh
node scripts/check.mjs examples/report.html --out ./shots
```

The checker flags clipping, overlapping labels, horizontal page overflow, unfilled placeholders and external requests. Use [`--expanded`](verification.md#check-expanded-evidence) to check for layout problems hidden inside folded evidence. Add [`--require-visible`](verification.md#check-the-default-reading-path) for each identifier or condition readers should find without unfolding evidence. Review the screenshots for meaning and accuracy.

## Contribute

Run `python3 scripts/verify.py` with Python 3.10+, Node.js 22+ and Chrome to test installation and all seven [diagram patterns](templates/figures/). The optional [evaluation suite](evals/README.md) compares two versions on nine writing tasks and 18 skill-selection prompts.

[MIT license](LICENSE)
