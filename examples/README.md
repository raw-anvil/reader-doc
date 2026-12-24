# With and without reader-doc

What can you tell a teammate after reading the first screen?

Both reports use the [same five on-call notes](notes.md) and the same brief. These are hand-written examples of two approaches. Actual model outputs vary.

> Write a one-page HTML incident report for the engineering team using only the attached notes. Include the current status, timeline, impact and follow-up.

| Without reader-doc | With reader-doc |
|---|---|
| [![Standard report with a summary and a five-row timeline](screenshots/without.png)](screenshots/without.png) | [![Visual report with the outcome, three metrics and an impact window](screenshots/report.png)](screenshots/report.png) |
| [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/without.html) · [Source](without.html) | [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/report.html) · [Source](report.html) |

Both screenshots show the first 1280 × 800 pixels. Select either image to enlarge it. Open the downloaded files locally to see the full reports, including the follow-up.

## What changes for the reader?

| Question | Without reader-doc | With reader-doc |
|---|---|---|
| Is login working again? | The summary says service recovered at 10:05. | The title gives recovery and duration. |
| How long did detection take? | Compare the 09:20 and 09:32 rows. | The first screen shows **12 min**. |
| Did the replacement fix it immediately? | Compare the last two rows. | The report shows the **7 min** gap and leaves its cause open. |
| Did 38% of users lose access? | The impact paragraph distinguishes the rate from the user count. | The peak rate and the unknown user count appear alongside the chart. |

The table makes exact events easy to look up. The visual report makes elapsed time easier to compare. Its curve is illustrative. The notes supply only the usual and peak rates.

## Same notes, shorter output

> Write a Slack update for the support team in under 60 words.

### Without reader-doc

> An expired certificate caused login failures starting at 09:20. The alert fired at 09:32, the team found the cause at 09:42 and replaced the certificate at 09:58. Login returned to normal at 10:05. Payments were unaffected.

### With reader-doc

> **Login is working again. Payments were unaffected.** Some login attempts failed between 09:20 and 10:05 after a certificate expired. The failure rate peaked at 38% of attempts. We don’t yet know how many customers were affected.

The support team can use the first line as a customer-facing status update. The [message outline](../types/message.md) leaves the response timeline in the engineering report.

## Run your own comparison

1. Copy [notes.md](notes.md) into two empty folders outside this repository. Use the same agent, model and settings in two fresh sessions.
2. In the first session, disable reader-doc or use a profile without it. Paste the report brief above and attach the notes.
3. In the second session, enable the skill and prefix that same brief with `/reader-doc` in Claude Code or `$reader-doc` in Codex. Attach the same notes.
4. Open both reports at the same width. Try the four questions above before scrolling. Check every number against the notes.

To inspect these two examples locally, run from the repository root with Node.js 22+ and Chrome installed.

```sh
node scripts/check.mjs examples/without.html --out shots
node scripts/check.mjs examples/report.html --out shots
```

[Back to installation](../README.md#install) · [Report outline](../types/report.md)
