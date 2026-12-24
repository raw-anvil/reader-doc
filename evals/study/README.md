# Can readers make the right call faster?

This offline pilot measures how accurately and quickly someone can use two incident reports. **No human results have been collected.** The screenshot shows the interface with a real [benchmark report](../paired/README.md).

![A report beside questions about timing, rates, evidence and customer communication](preview.png)

## Run a session

From the repository root, use Python 3.10+ and a desktop browser. No API keys, server, tracking or model calls are required.

```sh
work=$(mktemp -d)
python3 evals/study/study.py build "$work/sessions"
mkdir "$work/responses"
echo "$work"
```

1. Shuffle the twelve numbered files and give each consenting reader one unused file. Repeat full blocks for more readers. Keep the mapping and the answer key away from participants. Share only the individual HTML file.
2. Use a consistent desktop setup, ideally 1440 × 900 at 100% zoom. Ask participants to read independently and answer as accurately as possible. Each report stays visible during its four questions. A break separates the tasks.
3. Ask participants who want to share their responses to return their downloaded `reader-*.json` file. Put files in the responses folder. Never commit individual answers. Agree on retention and deletion before starting.
4. Summarize locally. Resist the temptation to peek at running scores and stop early. Decide the sample size and exclusion rules before recruitment.

```sh
python3 evals/study/study.py summarize "$work/responses"
```

## Read the results

- **Primary outcome:** correct answers out of four per report. The final question separately tests which status update a support team can safely share. The others cover elapsed time, denominators and certainty.
- **Secondary outcome:** median of each reader’s elapsed seconds with the skill minus their seconds without it. Negative values favor the skill. Count from report display to answer submission, including reading and scrolling. This measures task completion with the document available, not unaided recall.
- **Guard against speed at the expense of accuracy.** Report accuracy first, then both timing summaries. The perfect-pairs subset is exploratory and can introduce selection bias. No eligible pairs means no time estimate.
- A hidden tab or window narrowed below 1100 pixels flags an interruption. Keep those answers for accuracy and remove the whole pair from time summaries. The script rejects duplicate session IDs. A reload starts a new ID, so a facilitator still needs to prevent repeat participation.

## Design and limits

Each reader gets one login report and one export report, one per condition. The order of cases and the order of conditions vary independently. Across all twelve slots each of the twelve source reports appears once first and once second. Answer positions are shuffled identically for matched variants. The build checks source hashes before embedding reports in sandboxed frames. No condition labels appear in the interface, though readers may infer the condition from styling.

A complete block balances exposure. It does not guarantee statistical power. The two tasks differ in difficulty and the reports cover only fictional incidents. This pilot cannot establish general productivity gains. Publish aggregate outcomes, participant counts, missing sessions, interruptions and limitations together. Exports carry a version derived from the protocol ID, questions, answer key and report hashes. The scorer rejects mismatched versions. Bump the protocol ID when timing or scheduling changes.

[Study code and answer key](study.py) · [Offline regression tests](test_study.py)
