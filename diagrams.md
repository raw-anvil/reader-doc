# Make the figure carry the explanation

Cover the prose. A reader should still understand what happens from the labels and paths.

## Choose one question

For HTML, adapt the geometry and classes of a sample in `templates/figures/`.

| Question | Pattern | Sample |
|---|---|---|
| Who sets things up and what repeats? | Swimlanes | lanes.svg |
| Who calls whom, and what fails or retries? | Sequence | sequence.svg |
| What changes? | Aligned comparison | before-after.svg |
| When and for how long? | Timeline with impact band | incident.svg |
| Which option fits? | Bars on one scale | options.svg |
| Which states are reachable? | State transitions | states.svg |
| Where do values live and join? | Linked sample rows | data.svg |
| Which boundary does work cross? | Layers | [Study guide](types/study.md) |

Use a table for simple mappings and a charting tool for dense numerical data.

## Remove ambiguity

- Draw manual work from a human box (`.box.b`) with a dashed line (`.dash`) and frequency. Separate one-time setup from recurring work.
- Give each arrow a specific verb such as “reads” or “schedules for 09:00”. Point from actor to target, including from reader to data source.
- Give each line style one meaning. Add a legend inside the figure if needed. Pair color with another cue such as a cross for failure.
- Reuse concrete values from the text, such as post 12 at 09:00.
- Keep the normal path straight. Branch failures where they occur and follow them through retries, termination and human review.
- Remove irrelevant boxes. Split above nine boxes. Note important omissions below the figure.
- Put short explanations beside the objects. State the answer in the heading above. Reserve a one-line caption for any remaining condition.
- Mark illustrative curves or estimated lengths inside the diagram.
- When asked to redraw, identify what obscured ownership, sequence or purpose. Change the layout or grouping.

## Format

Use inline SVG in HTML for offline viewing. For Obsidian, Notion and GitHub use Mermaid blocks with `sequenceDiagram`, `flowchart TD`, `stateDiagram-v2` or `erDiagram`. Use `subgraph` for lanes and `-. verb .->` for manual actions.

## SVG geometry

Use `viewBox="-1 -1 842 H"` with 840 usable units. Use bold 14px `.t`, secondary 12.5px `.s` and centered `.m`. Budget 9 units per Latin character or 14 per full-width character (8 and 12.5 for secondary text). Add 24 units to box width. Shorten or split labels manually.

Place labels at least 8 units above horizontal arrows or 11 to the right of vertical lines. Leave label width plus 30 between boxes. Use template classes `.box`, `.box.a`, `.box.b`, `.box.w`, `.lane`, `.ln`, `.ln.a` and `.ln.w` for both themes. Define shared arrowheads only once. Add `role="img"` and an aria-label that states the answer in one sentence.
