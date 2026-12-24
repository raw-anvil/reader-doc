# Explain a system

Give a newcomer one example they can predict. For a single file, aim for 350–500 visible words. Preserve every requested case even if that takes more space.

## Show the outcome once

1. Name the behavior in the title. Explain the trigger and result in one or two sentences.
2. Trace one concrete input through the first-screen figure. Show the values immediately before and after a boundary. Separate human setup from automation.
3. Cover only the branches the figure leaves out. Use a compact condition → outcome table for peers. Include stop conditions, retries, fallback, and who observes failure where applicable.
4. Name the actual entry point, default resolver, callback and returned or thrown value where they first affect the result. Pair identifiers with plain language. Keep exceptions, surprising limits, evidence status and short line references visible.

For event dispatch, trace one event with its type omitted. In the visible path name the exact call that derives the type, the dispatch decision and the exact listener method that receives the event. If the file delegates a step without showing it, mark the limit.

## Keep evidence compact

Use one expandable source map for HTML. Link the pinned file once and list relevant line ranges in execution order. Add only evidence that changes how someone would verify the trace. Omit repeated walkthroughs, full listings and speculative rationale. Keep the example, table and source map in one fragment when using the page assembler.

Check with the map closed. Can a reader identify the deciding call, predict every requested outcome and tell what remains unknown?
