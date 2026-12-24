---
name: reader-doc
description: Create or revise technical documents and diagrams for human readers. Use for HTML artifacts, Obsidian or Notion pages, RFCs, ADRs, incident reports, system explanations, runbooks, references, study guides, PR descriptions and team updates. Trigger on requests to explain a flow visually, redraw a confusing diagram, compare options at a glance, walk through internals end to end, or turn findings into a shareable document.
---

# One reader goal, one answer on the first screen

Rewrite investigation notes around what the reader needs to do. When priorities conflict, choose accuracy first, then a visible answer, a clear diagram, brevity and finally visual polish.

## Short path for incident reports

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
