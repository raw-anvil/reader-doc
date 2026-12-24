---
name: reader-doc
description: Create or revise technical documents and diagrams for human readers. Use for HTML artifacts, Obsidian or Notion pages, RFCs, ADRs, incident reports, system explanations, runbooks, references, study guides, PR descriptions, Slack announcements, Markdown email drafts and team updates. Use for Korean requests such as 장애 보고서, 팀 공지 and 기술 문서. Trigger on requests to explain a flow visually, redraw a confusing diagram, compare options at a glance, walk through internals end to end, or turn findings into a shareable document.
---

# One reader goal, one answer on the first screen

Rewrite investigation notes around what the reader needs to do. When priorities conflict, choose accuracy first, then a visible answer, a clear diagram, brevity and finally visual polish.

## Progressive disclosure

Give readers a stopping point after the answer, then after one worked example. Put supporting evidence last. Keep conditions that change the answer, uncertainty, warnings, required actions and recovery visible beside the relevant claim. In flat formats use descriptive headings and links. Keep short messages short.

For HTML explanations and deep dives with source material, put the proof in closed native `<details class="fold"><summary>…</summary><div>…</div></details>` directly under the outcome it supports. Name the finding and evidence in each summary. Leave the example and main headings outside. Avoid nested folds and repeated prose. Check the page both closed and open.

## Direct paths for new documents

Resolve scripts from the loaded skill directory. The examples assume a Claude Code project install under `.claude/skills/reader-doc`. For Codex or Skills CLI installations, use the actual loaded path, typically `.agents/skills/reader-doc`. For personal installations, resolve the path under `$HOME` instead.

Use the matching path below when the supplied material is sufficient. Check each fact, omission and inference against the source. Keep the verification and writing rules below. Use the full workflow for revisions, unusual requirements or unsupported formats.

### Markdown

For these four standard tasks, write the finished text directly in one pass without reading outline or template files. Avoid intermediate drafts and repeating the file in chat. Use Obsidian frontmatter and a summary callout or a Notion quote when requested. Preserve source identifiers, units, dates and explicit unknowns. Never invent commands, test results or commitments.

- **ADR** (400 words). Lead with decision and reason, status, date and decider. Compare measured outcomes in a table, rejected options and reasons, accepted cost, mitigation, revisit triggers and known implementation links.
- **Runbook** (600). Trigger, risk, done condition, duration, prerequisites and access check. Number exact commands in fenced blocks with location, saved values and success signals. Add stop checks before risky steps, normal delays, final verification, rollback window, command and verification, error/action table, escalation and last test date or Untested.
- **Reference** (500). Pin source and give extraction command with verification status. Answer common lookups with examples. One ordered field table with required status, defaults, units, allowed values and unknowns. Interpret a complete example, traps and code-only exceptions. Distinguish fields in the source from behavior described in your own table. Avoid copying changing inventories.
- **Slack/email** (150). Lead with recipient, action, deadline and impact. Include exceptions and reply route. No heading, table or diagram. Slack manual paste uses plain bullets, connector Markdown uses double asterisks, mrkdwn uses single. For PRs use the message outline.

### English HTML explanations, proposals, deep dives and study guides

With Python and shell access, read only the matching type outline for content. Skip its template and layout instructions. Write trusted main content in `body.html` and run `python3 .claude/skills/reader-doc/scripts/page.py body.html doc.html` (adjust paths as needed). Use fresh paths. The script adds the page template, styles, navigation and scripts. Continue at step 5. If unavailable, follow the full workflow.

- For a proposal, keep measured causes consistent across the opening, comparisons and rollout. Include only unresolved questions. Use lanes for the before/after comparison.
- For a study guide, use the page assembler above. Render the architecture as lanes with arrows in the cell text. Spend custom SVG only on the required layer diagram. Reuse one worked example across chapters. Teach each rule once, combining practice and recall in 5–8 short details/summary questions. Keep the answer, prerequisites, version, reasoning, limits and sources. Write the fragment once without a second standalone HTML draft.
- For a deep dive, reproduce the entire deciding excerpt verbatim inside pre/code, escaping HTML only. No annotations or line numbers inside code. Put line notes below it. Use lanes for the opening trace and a compact scenario table for boundaries, failure states and recovery. Cover every outcome once, cross-link shared evidence and avoid unsolicited redesign proposals. Keep checks private.
- Start with `<header class="hero"><h1>…</h1><p class="lead">…</p>`, decisions in `.ask`, then the first-screen diagram and close the header.
- For aligned comparisons or traces use `<lanes title="What changes">` with one plain line per row, then `</lanes>`. Each line has a lane name and one to three short cells separated by |. Include times, sequence or arrows in labels. For branches or layers use inline SVG in `<figure><div class="fig" tabindex="0">` with viewBox, aria-label, .box, .ln, .t (bold), .m (center). Keep assets offline.
- Use `<section class="chapter" id="slug"><header><h2>…</h2></header>…</section>` for automatic contents on long guides. Optional nested .sec with id needs h3. Short documents use .sec without ids and h2. Wrap tables in .table.wide with thead and tbody, code in pre. Keep exact code, source references and all outline requirements.

### Incident reports

For English or Korean offline HTML with at least two known events, skip template reads. Write plain text in `incident.json`, then run `python3 .claude/skills/reader-doc/scripts/incident.py incident.json doc.html` with a fresh output path. The script calculates elapsed time between the first and last events. Include `"lang":"ko"` for Korean.

- `title`: incident and current status. `summary`: impact, unaffected areas and request.
- `metrics`: 1–3 complete strings with exact rates, usual values, counts and denominators. Keep source labels alongside values.
- `events`: ordered [“HH:MM”, “event label”] pairs in one time zone. Prefix every next-day time with +1 and a space, e.g. “+1 00:15”. Use +2 for day two and so on. Never guess a day change.
- `cause`: state confirmed cause or label hypotheses, supporting evidence and how to verify. Avoid inferring causality from timing.
- `unknowns`: include missing counts and evidence. `followup`: action, owner, deadline, completion check. Flag unassigned details and separate proposals from commitments.

Continue at step 5 and verify the handoff. If the format does not fit or rendering is unavailable, use the full workflow below.

## Workflow

1. Choose one row and read only its outline. Split distinct goals into linked documents. For a redraw or comparison, choose the closest reader goal.

| Reader goal | Outline | First screen | Word limit |
|---|---|---|---:|
| Understand a system | [Explanation](types/explain.md) | Trace one case | 1,000 |
| Assess an incident or investigation | [Report](types/report.md) | Timeline and impact window | 800 |
| Approve a proposal or RFC | [Decision](types/decision.md) | Before and after or options | 1,500 |
| Understand internals end to end, explicitly requested | [Deep dive](types/deep.md) | System map | None |
| Study an assigned topic | [Study guide](types/study.md) | Architecture | None |
| Revisit a past decision | [ADR](types/adr.md) | Decision | 400 |
| Complete a procedure | [Runbook](types/howto.md) | When to act | 600 |
| Look up a value | [Reference](types/reference.md) | Source and lookup | 500 |
| Reply to a notification | [Message](types/message.md) | Request | 150 except PRs |

2. List facts one per line. Mark each verified, inferred or unknown. Use only these facts. Follow [source rules](sync.md) for values derived from code. For messages, finish with the message outline and skip steps 3–5.
3. For the first five rows, read [diagram guidance](diagrams.md) and draw the first-screen figure before writing. Use prose for reasons, exceptions and limits the diagram cannot show.
4. Follow [format guidance](media.md). For HTML, copy [the page template](templates/page.html) and fill it in.
5. Check HTML using Node.js 22+ and Chrome. For expandable evidence add `--expanded` to inspect both states. Resolve paths relative to this skill directory.

   ```sh
   node "$SKILL_DIR/scripts/check.mjs" "$DOCUMENT" --out "$TEMP_DIR"
   ```

   Fix every failure. Inspect light-first, all light sections, dark-first and phone-first in order. Can a reader answer the question from the first screen? Could they misread an arrow? Does the figure match the facts? Remove repetition and rerun after changes. If a check is unavailable, say what remains unverified.

## Verify the handoff

Before delivery, compare numbers and denominators, event/time pairs, cause versus hypothesis, explicit unknowns and proposed versus assigned actions against the source. For supplied claim files or automatic repair, follow [source verification](verification.md).

## Writing

- Give each sentence one fact. Keep evidence out of parenthetical asides.
- Make headings tell the story. “The worker reads the schedule every hour” tells readers what happens.
- Define team vocabulary at first use. Above five terms, collect meanings, storage locations and request or response fields in a glossary. Follow the project glossary when available.
- Mark unmeasured numbers as estimates or pending measurement and invented values as examples. Leave missing causes, owners and deadlines explicitly unknown.
- Match the recipient’s tone. Use formal language for external audiences and edit before sending.

## Code references

Collect references at section ends or in a reading map ordered by execution, with what to inspect and a link. Pin links to a commit. For a local repository use `path:line@shortSHA`. Verify line numbers with `git show <sha>:<path>`. Pair identifiers with plain language once, then use plain language. Deep dives keep the identifiers.

Use dedicated tools for quantitative charts or animated walkthroughs. For skill changes, follow [the evaluation guide](evals/README.md) and record comparisons in CHANGELOG.md.
