# Explain a system

Give a newcomer a mental model before they change anything.

## First screen

1. Name the behavior in the title. “Scheduled posts go out by email on the hour.”
2. Explain when the system acts and what changes in one or two sentences.
3. Trace one example through a diagram. Separate human setup from automation with lanes.

## Follow the same example

4. Reuse the diagram’s values from start to finish. Show time or state changes in a `.trace` or figure. Include values on both sides of a boundary.
5. Identify the stopping point, retry count and who sees the final failure.
6. Explain surprising choices and rejected approaches only when evidence exists.
7. Contrast common expectations with actual limits.
8. When source is available, put the reading map, implementation notes and secondary examples in expandable HTML evidence. Keep short line references visible. A reader who opens nothing should still predict what happens next and why.

Introduce one concept just before use. Avoid repeating the trace as rules. Link to separate references or runbooks for complete lists and procedures. Omit unrelated development history.
