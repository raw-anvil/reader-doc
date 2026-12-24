# With and without reader-doc

[Real code · p-limit explanation and deep dive](p-limit/README.md) · [Incident report](#engineering-report) · [Support message](#support-message)

We ran **Claude Sonnet 5.6** in fresh Claude Code sessions using the [same fictional incident](notes.md). Each pair received byte-identical user prompts. The published files are the original outputs. This is one incident and one run per condition for each prompt. Results can vary.

## Engineering report

[Exact prompt with notes](html-prompt.txt)

> Write a one-page HTML incident report for the engineering team using only the attached notes. Include the current status, timeline, impact and follow-up. Save a self-contained offline file as report.html.

| Without reader-doc | With reader-doc |
|---|---|
| [![Baseline report with a summary and a five-row timeline](screenshots/without.png)](screenshots/without.png) | [![Visual report with the outcome, three metrics and an impact window](screenshots/report.png)](screenshots/report.png) |
| [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/without.html) · [Source](without.html) | [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/report.html) · [Source](report.html) |

Both screenshots show the first 1280 × 800 pixels. Select either image to enlarge it. Open the downloaded files locally to see the full reports, including the follow-up.

### What changed?

| Question | Without reader-doc | With reader-doc |
|---|---|---|
| When did login recover? | The green status box gives 10:05. | The title gives 10:05 and the 45-minute duration. |
| How long did detection take? | The 09:32 row says 12 minutes. | The response breakdown says 12 minutes and adds the 7-minute recovery interval after replacement. |
| How many people were affected? | The impact table says the count is unknown. | The first row of metrics places “Unknown” next to the 38% peak failure rate. |
| What happens next? | Assign an owner and deadline. | Three proposed actions cover cause, prevention and counting affected users. All are marked unassigned. |

The baseline is shorter. The visual report adds a timeline and proposed follow-up work. The notes do not establish that the team agreed to those proposals.

## Support message

[Exact prompt with notes](slack-prompt.txt)

The first Slack trial exposed a useful distinction. Claude had access to the skill in one session but skipped it. Both runs wrote the message directly. See the [initial prompt](slack-auto-prompt.txt), [unavailable output](slack-auto-without.md) and [available but unused output](slack-auto-with.md).

For the comparison below we added the same instruction to **both** sessions, “If the reader-doc skill is available, invoke it before writing. Otherwise proceed normally.” The tool logs confirm one invocation.

### [Without reader-doc](slack-without.md)

```text
*Login incident resolved*

Login failures began at 09:20 when a certificate expired, peaking at 38% (usual: 0.2%). We replaced the certificate at 09:58, and login was back to normal at 10:05. Payments were unaffected.

We don't have a count of affected users. No follow-up owner or deadline yet.
```

### [With reader-doc](slack-with.md)

```text
Login is back to normal as of 10:05. Payments were unaffected.

• Impact: failures began at 09:20 and peaked at 38% (usual: 0.2%).
• Cause and fix: an expired certificate, replaced at 09:58.
• Unknown: unique users affected. Follow-up has no owner or deadline yet.
```

The first message opens with the incident status. The second also tells support in the opening line that payments were unaffected.

## How we ran it

- Claude Code 2.1.358 resolved the `sonnet` alias to `claude-sonnet-5-6` in all six sessions. We used separate working directories, project-only settings, strict MCP configuration and no session persistence.
- Baseline directories started empty. For the other condition we copied [the skill at 9b45d17](https://github.com/raw-anvil/reader-doc/tree/9b45d175bf5111a32b81d52240037ea9da26399e) into `.claude/skills/reader-doc/`. Only SKILL.md, diagrams.md, media.md, sync.md, types, templates and scripts were included. Neither condition had access to example answers in its working directory.
- Both sides had the same tools. We checked for a `Skill` call naming `reader-doc`. The report run also read the report outline, diagram and format guides, HTML template and incident SVG. The Slack run read the message outline.
- [Run records](runs.json) include the resolved model, skill availability, tool calls with file basenames and SHA-256 hashes of prompts and outputs. Private session details are omitted. We renamed files for display and captured the HTML separately using the repository checker.

## Repeat the comparison

Use a fresh working directory for each condition as described above. Set `PROMPT` to the absolute path of a downloaded prompt file. Each command uses your Claude account and can incur charges.

```sh
tools=Skill,Read,Write,Edit,Glob,Grep
input=$(cat "$PROMPT" && printf x)
claude -p "${input%x}" --model sonnet --setting-sources project \
  --strict-mcp-config --no-session-persistence --output-format stream-json \
  --verbose --tools "$tools" --allowedTools "$tools"
```

[Installation](../README.md#install) · [Report outline](../types/report.md) · [Message outline](../types/message.md)
