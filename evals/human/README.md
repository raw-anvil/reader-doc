# Developer reading test

[Open the test](https://raw-anvil.github.io/reader-doc/study.html) before looking at the demo or the quiz. This page lets developers compare task time and accuracy. We have no participant results to report yet.

## Run a team session

1. Choose Explanation or Deep dive and select **Get invitation links**. Shuffle the participant list and give each person a distinct link. Use another set for each additional group of 20. Keep screen sizes and working conditions similar.
2. Ask each person to participate once, use only the displayed documents and submit four answers per round. The break is untimed. Both scores and the answer review appear after round two.
3. Explain who will see the results and when you will delete them. Participants can choose **Download my JSON** and share it privately. Files contain a random session ID, test version, assignment, answers, durations and interruption flags. No name is requested. The page never uploads responses.
4. Choose **Load result files** and select all consenting participants’ files together. Each selection replaces the previous summary. The page checks assignments, recomputes scores, skips incompatible records and counts each session ID once. A new attempt gets a new ID.

## Interpret the comparison

Each reader gets one plain and one reader-doc [walkthrough](../source-lab/README.md) on different projects to avoid repeating the questions. A complete set of 20 assigns each project twice per condition in each round position. Personal tests draw a random assignment. The question set stays fixed per project across conditions and answer choices appear in random order. Styles may reveal the condition even though labels are withheld.

- Accuracy is correct answers divided by four times the number of completed sessions per condition. The difference is in percentage points.
- Elapsed time runs from document display through submission, including reading, scrolling and answering. If the tab becomes hidden or the page is left during a round, both times are excluded from group timing. Scores remain eligible. Other distractions can go undetected.
- Each document type has its own summary. It shows each condition’s median time and the median of individual differences (with minus without). Negative time means faster with reader-doc. Look at accuracy alongside speed.

Report sample sizes and incomplete assignments. A block of 20 balances assignments but does not guarantee statistical power. Prior knowledge, question difficulty, device and missing results can affect the comparison. Files are editable and the quiz is public. Use this for voluntary evaluation, never for assessing individual developers.

## Reproduce locally

Run `python3 -m http.server 8563 --bind 127.0.0.1 -d docs` from the repository root and open [the local test](http://127.0.0.1:8563/study.html).

Run `python3 evals/human/build.py` after changing the [questions](../reader/quiz.txt) or preview bundle. Both inputs determine the test version. Increment the protocol in the builder when assignment, scoring or timing rules change. Check with `python3 evals/human/build.py --check` and `node evals/human/test.mjs`.
