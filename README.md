# reader-doc

A skill for **Claude Code and Codex** that turns engineering notes into visual explanations, incident reports and runbooks.

[Compare outputs](examples/README.md) · [Install](#install) · [Try the example](#try-the-example) · [Document types](#document-types) · [Checks](https://github.com/raw-anvil/reader-doc/actions/workflows/check.yml)

## Same incident, two ways to read it

![Before, a list of on-call messages. After, an incident report showing 45 minutes of impact, a 12-minute alert delay and an unknown user count.](examples/before-after.svg)

## What does the skill change?

Give both writers the [same notes](examples/notes.md) and ask for a one-page incident report. How quickly can you tell how long it took to detect the problem?

| Without reader-doc | With reader-doc |
|---|---|
| [![A standard report lists onset and alert times in a table.](examples/screenshots/without.png)](examples/screenshots/without.png) | [![The visual report highlights the 12-minute detection delay.](examples/screenshots/report.png)](examples/screenshots/report.png) |
| Compare 09:20 and 09:32 in the timeline. | Read **12 min** beside the peak failure rate. |

[Compare both HTML reports and Slack updates →](examples/README.md) · [Download the visual report](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/report.html)

These hand-written examples illustrate the two formats. Your agent’s output will vary.

## Install

On macOS or Linux, run these commands, then open a new session.

```sh
git clone https://github.com/raw-anvil/reader-doc.git
cd reader-doc
sh install.sh both
```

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

> **Login is working again.** Some login attempts failed between 09:20 and 10:05 after a certificate expired. Payments were unaffected. We don’t yet know how many customers experienced a failed login.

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

The checker flags clipping, overlapping labels, horizontal page overflow, unfilled placeholders and external requests. Review the screenshots for meaning and accuracy.

## Contribute

Run `python3 scripts/verify.py` with Python 3.10+, Node.js 22+ and Chrome to test installation and all seven [diagram patterns](templates/figures/). The optional [evaluation suite](evals/README.md) compares two versions on nine writing tasks and 18 skill-selection prompts.

[MIT license](LICENSE)
