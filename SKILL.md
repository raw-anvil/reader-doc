---
name: reader-doc
description: Create or revise technical documents and diagrams for human readers. Use for HTML artifacts, Obsidian or Notion pages, RFCs, ADRs, incident reports, system explanations, runbooks, references, study guides, PR descriptions and team updates. Trigger on requests to explain a flow visually, redraw a confusing diagram, compare options at a glance, walk through internals end to end, or turn findings into a shareable document.
---

# One reader goal, one answer on the first screen

Rewrite investigation notes around what the reader needs to do. When priorities conflict, choose accuracy first, then a visible answer, a clear diagram, brevity and finally visual polish.

## Direct paths for new English documents

Use the matching path below when the supplied material is sufficient. Check each fact, omission and inference against the source. Keep the verification and writing rules below. Use the full workflow for revisions, unusual requirements or unsupported formats.

### Markdown

For these four standard tasks, write the finished text directly in one pass without reading outline or template files. Avoid intermediate drafts and repeating the file in chat. Use Obsidian frontmatter and a summary callout or a Notion quote when requested. Preserve source identifiers, units, dates and explicit unknowns. Never invent commands, test results or commitments.

- **ADR** (400 words). Lead with decision and reason, status, date and decider. Compare measured outcomes in a table, rejected options and reasons, accepted cost, mitigation, revisit triggers and known implementation links.
- **Runbook** (600). Trigger, risk, done condition, duration, prerequisites and access check. Number exact commands in fenced blocks with location, saved values and success signals. Add stop checks before risky steps, normal delays, final verification, rollback window, command and verification, error/action table, escalation and last test date or Untested.
- **Reference** (500). Pin source and give extraction command with verification status. Answer common lookups with examples. One ordered field table with required status, defaults, units, allowed values and unknowns. Interpret a complete example, traps and code-only exceptions. Distinguish fields in the source from behavior described in your own table. Avoid copying changing inventories.
- **Slack/email** (150). Lead with recipient, action, deadline and impact. Include exceptions and reply route. No heading, table or diagram. Slack manual paste uses plain bullets, connector Markdown uses double asterisks, mrkdwn uses single. For PRs use the message outline.

### HTML explanations, proposals, deep dives and study guides

With Python and shell access, read only the matching type outline for content. Skip its template and layout instructions. Write trusted main content in `body.html` and run `python3 .claude/skills/reader-doc/scripts/page.py body.html doc.html` (adjust paths as needed). Use fresh paths. The script adds the page template, styles, navigation and scripts. Continue at step 5. If unavailable, follow the full workflow.

- For a proposal, keep measured causes consistent across the opening, comparisons and rollout. Include only unresolved questions. Use lanes for the before/after comparison.
- For a study guide, use the page assembler above. Render the architecture as lanes with arrows in the cell text. Spend custom SVG only on the required layer diagram. Reuse one worked example across chapters. Teach each rule once, combining practice and recall in 5–8 short details/summary questions. Keep the answer, prerequisites, version, reasoning, limits and sources. Write the fragment once without a second standalone HTML draft.
- For a deep dive, reproduce the entire deciding excerpt verbatim inside pre/code, escaping HTML only. No annotations or line numbers inside code. Put line notes below it. Use lanes for the opening trace and a compact scenario table for boundaries, failure states and recovery. Cover every outcome once, cross-link shared evidence and avoid unsolicited redesign proposals. Keep checks private.
- Start with `<header class="hero"><h1>…</h1><p class="lead">…</p>`, decisions in `.ask`, then the first-screen diagram and close the header.
- For aligned comparisons or traces use `<lanes title="What changes">` with one plain line per row, then `</lanes>`. Each line has a lane name and one to three short cells separated by |. Include times, sequence or arrows in labels. For branches or layers use inline SVG in `<figure><div class="fig" tabindex="0">` with viewBox, aria-label, .box, .ln, .t (bold), .m (center). Keep assets offline.
- Use `<section class="chapter" id="slug"><header><h2>…</h2></header>…</section>` for automatic contents on long guides. Optional nested .sec with id needs h3. Short documents use .sec without ids and h2. Wrap tables in .table.wide with thead and tbody, code in pre. Keep exact code, source references and all outline requirements.

### Incident reports

For a standard English offline HTML handoff with four known same-day times (onset, alert, intervention, recovery), use this path when Python and a shell are available. Skip outline and template reads. Write `incident.json` with plain text, then run `python3 .claude/skills/reader-doc/scripts/incident.py incident.json report.html` from the project (adjust skill and output paths if needed). It creates a new file. Preserve existing files. The renderer supplies styles, diagram, duration and intervals.

- `title`: incident and current status. `summary`: impact, unaffected areas and request.
- `metrics`: 1–3 complete strings with exact rates, usual values, counts and denominators. Keep source labels alongside values.
- `events`: four ordered [“HH:MM”, “event label”] pairs. Use concrete labels up to 24 characters.
- `cause`: state confirmed cause or label hypotheses, supporting evidence and how to verify. Avoid inferring causality from timing.
- `unknowns`: include missing counts and evidence. `followup`: action, owner, deadline, completion check. Flag unassigned details and separate proposals from commitments.

Use exactly these seven keys. Continue at step 5 and verify the handoff. If the format does not fit or rendering is unavailable, use the full workflow below.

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
5. Check HTML using Node.js 22+ and Chrome. Resolve paths relative to this skill directory.

   ```sh
   node "$SKILL_DIR/scripts/check.mjs" "$DOCUMENT" --out "$TEMP_DIR"
   ```

   Fix every failure. Inspect light-first, all light sections, dark-first and phone-first in order. Can a reader answer the question from the first screen? Could they misread an arrow? Does the figure match the facts? Remove repetition and rerun after changes. If a check is unavailable, say what remains unverified.

## Verify the handoff

Before delivery, compare numbers and denominators, event/time pairs, cause versus hypothesis, explicit unknowns and proposed versus assigned actions against the source. For HTML with a reviewer-supplied claim file, use `python3 scripts/review.py report.html claims.json fresh-output-dir` from the skill directory. For timelines with a supplied event mapping, add `--timeline events.json` and inspect any missing or conflicting event times. For supplied quantity, cause or certainty mappings, add `--bindings bindings.json`. Compare conflicting excerpts against the source. Missing evidence may indicate unfamiliar wording. Read review.json and fix verified defects in a copy. Recheck the entire document after each edit. Stop after two unsuccessful revisions and report unresolved items. Preserve the original. See [verification examples](evals/paired/README.md) for optional paid automation. A passing pattern check still needs a meaning check.

## Writing

- Give each sentence one fact. Keep evidence out of parenthetical asides.
- Make headings tell the story. “The worker reads the schedule every hour” tells readers what happens.
- Define team vocabulary at first use. Above five terms, collect meanings, storage locations and request or response fields in a glossary. Follow the project glossary when available.
- Mark unmeasured numbers as estimates or pending measurement and invented values as examples. Leave missing causes, owners and deadlines explicitly unknown.
- Match the recipient’s tone. Use formal language for external audiences and edit before sending.

## Code references

Collect references at section ends or in a reading map ordered by execution, with what to inspect and a link. Pin links to a commit. For a local repository use `path:line@shortSHA`. Verify line numbers with `git show <sha>:<path>`. Pair identifiers with plain language once, then use plain language. Deep dives keep the identifiers.

Use dedicated tools for quantitative charts or animated walkthroughs. For skill changes, follow [the evaluation guide](evals/README.md) and record comparisons in CHANGELOG.md.
