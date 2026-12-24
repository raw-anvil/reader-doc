# reader-doc

Turn engineering notes into a document someone can act on. A skill for **Claude Code and Codex** with nine document types, seven diagram patterns and a browser check for the finished page.

> “Our welcome email sometimes fails and blocks signup. Show the team what changes if we send it after registration.”

![Moving email delivery after signup lets users reach the home screen during a mail outage.](templates/figures/before-after.svg)

The first screen gives the answer. The rest follows one example through the system, including what breaks and how to tell.

## Install

On macOS or Linux, clone once and link both tools to the same checkout.

```sh
git clone https://github.com/raw-anvil/reader-doc.git
cd reader-doc
sh install.sh both
```

| Tool | Command | Personal skill location |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `sh install.sh claude` | `~/.claude/skills/reader-doc` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `sh install.sh codex` | `~/.codex/skills/reader-doc` and `~/.agents/skills/reader-doc` for discovery |

Keep the checkout in place. The installer uses symbolic links and stops on conflicting installations. To update, run `git pull --ff-only` in the checkout. After a history rewrite, use a fresh clone and review any existing links first.

## Try it in a new session

**Claude Code**

```text
/reader-doc Turn these incident notes into a one-page HTML report.
Login failed from 09:20 to 10:05. We replaced the expired certificate
at 09:58. Payments were unaffected. We don't know how many users saw it.
```

**Codex**

```text
$reader-doc Trace one request through this repository’s retry logic.
Show me exactly what happens at the timeout boundary, end to end.
Include the deciding code and a diagram I can open offline.
```

## Pick the reader’s next step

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
node scripts/check.mjs ./report.html --out ./shots
```

The checker flags clipping, overlapping labels, horizontal page overflow, unfilled placeholders and external requests. Review the screenshots for meaning and accuracy.

## Contribute

Run `python3 scripts/verify.py` with Python 3.10+, Node.js 22+ and Chrome to test installation and all seven [diagram patterns](templates/figures/). The optional [evaluation suite](evals/README.md) compares two versions on nine writing tasks and 18 skill-selection prompts.

[MIT license](LICENSE)
