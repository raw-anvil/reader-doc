# Developer reading test

[Open the test](https://raw-anvil.github.io/reader-doc/study.html) before looking at the demo or the quiz. This page lets developers compare task time and accuracy. [See cumulative results](https://raw-anvil.github.io/reader-doc/#community) for the current test version.

Version 2 uses the original plain outputs and the [progressive skill outputs](../disclosure/README.md). Earlier sessions stay separate. During the test readers may open evidence sections, and elapsed time includes those interactions.

## Contribute directly

After round two, check the developer consent box and select **Share results**. Skipping this step keeps your scores and timing local. No file exchange or account is required. The page fetches public totals separately, without sending your results.

The [collector](api/worker.mjs) stores a fresh random ID, test version, document type, two scores and eligible durations rounded to whole seconds. It retains the records for ongoing comparison and retry deduplication. The app omits credentials and referrer, names, project assignments and individual answers. Hosting services process network metadata. The service has no participant accounts or self-service deletion. Share only if comfortable with this.

Each document type has its own count. Accuracy and mean time update independently in complete groups of five, in submission order. Both times must be uninterrupted and between 5 seconds and 1 hour each. Averages use the same sessions in both conditions for each metric. Each change is the reader-doc mean minus the plain mean. A positive accuracy difference means more correct answers. A negative time difference means faster completion.

Counts represent self-selected sessions. We cannot verify developer status, prevent someone starting a fresh session or rule out fabricated scores. Topic and order can be unbalanced. These descriptive results alone cannot establish a causal effect.

The [public endpoint](https://reader-doc-results.publicthyme64.chatgpt.site/?version=ff75d216fe143c3e) runs separately from GitHub Pages on Sites with D1. The deployed Worker and [schema](api/schema.sql) are mirrored here. Run `node evals/human/api/test.mjs` with Node 22.13+ for in-memory checks. When changing the study version, update both the Worker and `docs/community.mjs` and redeploy the collector separately. Keep old data separate.

## Run a private team session

1. Choose Explanation or Deep dive and select **Get invitation links**. Copy the list once, shuffle the participant names and assign links from the top down. Keep the original list as reloading may reorder it. Use another set for each additional group of 20. Keep screen sizes and working conditions similar.
2. Ask each person to participate once, use only the displayed documents and submit four answers per round. The break is untimed. Both scores and the answer review appear after round two.
3. Explain who will see the results and when you will delete them. Participants can choose **Download my JSON** and share it privately. Files contain a random session ID, test version, assignment, answers, durations and interruption flags. No name is requested. Importing files never contributes them to the public comparison.
4. Choose **Load result files** and select all consenting participants’ files together. Each selection replaces the previous summary. The page checks assignments, recomputes scores, skips incompatible records and counts each session ID once. A new attempt gets a new ID.

## Small teams and invitation order

Previously the first five links all started without the skill. Each pair of consecutive links now uses the same two projects and swaps which document gets the skill. If everyone invited finishes, taking the first five links gives a 3–2 split in either direction. Across every prefix of all 20 possible invitation lists, the biggest difference between the two starting counts fell from five to one.

There is a trade-off for partial groups. With five links the topics appear one to three times each instead of exactly twice. After ten links every project appears once per condition in each round position. Twenty links cover both directions of project pairing. Missing responses and interruptions can still skew the sample. The local report shows the observed starting counts separately for scores and timing.

Run `node evals/human/test.mjs` to check every list and group size. Only invitation presentation order changed. Existing slot numbers, personal assignment, question sets, result files and scoring remain compatible. The public aggregate has no assignment data, so these checks cannot establish that its volunteers are balanced.

## Interpret local results

Each reader gets one plain and one reader-doc [walkthrough](../source-lab/README.md) on different projects to avoid repeating the questions. A complete set of 20 assigns each project twice per condition in each round position. Personal tests draw a random assignment. The question set stays fixed per project across conditions and answer choices appear in random order. Styles may reveal the condition even though labels are withheld.

- Accuracy is correct answers divided by four times the number of completed sessions per condition. The difference is in percentage points.
- Elapsed time runs from document display through submission, including reading, scrolling and answering. If the tab becomes hidden or the page is left during a round, both times are excluded from group timing. Other distractions can go undetected.
- As in the public comparison, both rounds must last 5 seconds to 1 hour inclusive, measured before rounding. Interruptions take precedence in exclusion counts. All scores count. Personal results still show raw times. Expand **Include all uninterrupted durations for comparison** to see the previous team medians when the cutoff changes the sample. Excluding fast or slow readers can affect the direction of the difference.
- Each document type has its own summary. It shows each condition’s median time and the median of individual differences (with minus without). Negative time means faster with reader-doc. Look at accuracy alongside speed.

Report sample sizes and incomplete assignments. A block of 20 balances assignments but does not guarantee statistical power. Prior knowledge, question difficulty, device and missing results can affect the comparison. Files are editable and the quiz is public. Use this for voluntary evaluation, never for assessing individual developers.

## Reproduce locally

Run `python3 -m http.server 8563 --bind 127.0.0.1 -d docs` from the repository root and open [the local test](http://127.0.0.1:8563/study.html).

Run `python3 evals/human/build.py` after changing the [questions](../reader/quiz.txt) or preview bundle. Both inputs determine the test version. Increment the protocol in the builder when assignment, scoring or timing rules change. Check with `python3 evals/human/build.py --check` and `node evals/human/test.mjs`.

## Keyboard navigation

On small screens, the reading material stays above the questions. The page reserves its height when scrolling to a focused control. The original layout applied a margin to the question group, but focus moves to individual answers.

With the same 20 saved documents, a fixed choice order and Chrome, we checked each focused control's center while tabbing forward through four answer groups to Submit and back again. Each size has 180 focus checks. No answers were submitted.

| Viewport | Covered by the document at 7ed52dd | Covered after the fix |
|---|---:|---:|
| 390 × 844 | 40 | 0 |
| 740 × 340 | 160 | 0 |
| 320 × 480 | 32 | 0 |
| 1280 × 800 | 0 | 0 |

To reproduce, start the local server above. With playwright-core available and CHROME_PATH set to your Chrome executable, run `node evals/human/keyboard.cjs`. Pass a different local base URL as the first argument to compare another checkout. The test uses viewport emulation and native keyboard events. It does not assess physical devices, screen readers or human performance.
