# Deep dive

Readers should be able to predict concrete outcomes without opening the source. Let the first screen and contents serve skimmers. Preserve depth in the chapters.

## When to use it

Require an explicit request for a very detailed, in-depth or end-to-end understanding. Ordinary explanations, “more detail” alone and requests for brevity go to [explanation](explain.md). Assignments go to [study](study.md). Use [decision](decision.md) for approval and link a separate deep dive if the background is long.

## Inventory before writing

Find every entry point (API, screen, job, script, event), store (table, cache, index) and reader in the code. Derive sections from that list. Identify plausible flows confirmed absent. Recheck notes and README claims against the code and flag disagreements.

## Structure

1. Fit the title, one-sentence answer, full diagram of one example and three key points into the first screen in one column.
2. List every chapter and section in a contents panel with current position.
3. Follow the reader’s questions about actors, one end-to-end case, each internal flow, divergences and rationale.
4. End with complete API, table, error and constant inventories, a scenario lookup table, a code reading map and the [source line](../sync.md).

## Fill the applicable fields

Skip irrelevant fields. Label unknowns explicitly.

| Section | Required evidence |
|---|---|
| Flow | Steps with actual values, state or rows before and after, decision code with line notes, boundary values, failure residue with detection and recovery, rationale and rejected alternatives |
| Rule | One-line rule, input and outcome table across both sides of each boundary, excerpt, reason, exceptions and consequences of violations |
| Component | Actual name, responsibilities, exclusions and location |
| Data | Meaning, writers, readers, NULL and zero semantics per field |
| Inventory | Every entry and total count. Collapse long lists without omissions |
| Measurement | Date, method, exclusions and reasons similar numbers differ |

Link back to shared failures or reasons. Cite comments and decision records. Label inferences and never fabricate intent.

## Make the details usable

- Ask questions in chapter titles and answer them in section titles. “How do we know it finished?” leads to “The client polls every two seconds.”
- Reuse the opening case and its values throughout. Label invented examples.
- Zoom into the overview using consistent names and one meaning per color. Compare peers using the same fields.
- Extract the exact deciding function from the pinned SHA, typically 5–25 lines. Keep the excerpt copyable and unchanged. Put matching numbered explanations for current and proposed code below the blocks, outside the source.
- Introduce class, function, table, field and error names in plain language and keep using real identifiers.
- Place evidence immediately above excerpts or at section ends. Mark provisional, estimated and unverified claims locally and collect them at the end.

## Dispatch and callbacks

When a flow delegates work, keep a short call path visible beside the worked example. For each omitted input, write a visible line with “missing input → exact resolver call → resulting value or type”. Copy the qualified method name directly from the default branch. A generic phrase such as “resolve type” loses the call. Name the entry point, handoff and final callback just as precisely. Identify who handles a rejected handoff or a thrown callback and whether the next item runs. Distinguish submitting work from executing it. If a link is outside the supplied source, mark the gap.

## Interaction and layout

In HTML keep a compact path through the answer, example and scenario outcomes. Keep reasons, boundaries, failures and limits visible. Put exact code with line notes, detailed derivations, inventories and supplementary traces inside closed evidence sections. Use specific summaries such as “Why rejection runs A inline · execute(), lines 42–57”. Preserve all evidence. Keep headings and contents targets outside the folds. Add interaction only for tangled branches. Make the initial diagram meaningful and give each branch a written explanation.

Copy `templates/page.html` and remove unused blocks. Default to `<body class="toc">` for a sidebar. For a linear story of at most seven chapters without subsections, use `<body class="bands">` for top navigation. Keep prose in a narrow column around 45 full-width characters wide. Expand figures, tables and code. Use `.code` for excerpts and `.facets` for boundaries, failures and reasons. Preserve structure in other media using [format guidance](../media.md).

No word cap. Cut repetition and empty sentences. If coverage feels thin, look for missing values, boundaries, failures or reasons.

## Before delivery

- [ ] Map every inventoried flow to a section. Check all six flow fields and distinguish inapplicable from uninvestigated.
- [ ] Write ten hard questions about boundaries, concurrency, failure, recovery and money. Locate each answer and fill gaps.
- [ ] If a benchmark document was supplied, compare sections, trace steps, example values, tables and figures, excerpts, edge cases and failures, reasons and character count on the same scale. Identify and address missing kinds of evidence.
- [ ] Read the first screen and contents independently. Each must make sense alone. With all evidence closed, locate the deciding calls and failure outcomes without reading the excerpts. Pass the qualified resolver and callback names as separate `--require-visible` arguments to the HTML checker. If the checker cannot run, search the visible prose and summaries for both exact names.
