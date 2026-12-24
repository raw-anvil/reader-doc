# Study guide

Teach the assigned scope to a study group. Use HTML with `<body class="toc">` by default. Follow [format guidance](../media.md). There is no word cap. Remove prose that repeats a figure.

1. Open with the title, a two- or three-sentence answer and an architecture diagram showing connections and who touches the data. Each chapter zooms into one part.
2. Give the source version, prerequisites, assignment links and chapters experienced readers can skip.
3. Ask one question per chapter. Work through real values with a reason for each step. Put explanations next to diagram elements. Define terms just before use. Change one input or condition for immediate practice and hide the answer in `<details>`.
4. Include the layer diagram below. Trace one request across layers and connect it to earlier chapters in a paragraph.
5. Solve each assignment with reasons and show the path to the answer.
6. State the accurate explanation first. Mark misconceptions as false and explain why.
7. Mix chapters in five to eight self-test questions with collapsed answers. Set aside two or three for delayed recall a few days later.
8. Separate verified claims from unknowns and provide a code reading map.

## Layer diagram

Follow the layered teaching approach of Choi Ho-seong. Stack USER MODE, KERNEL MODE and HARDWARE from top to bottom. Show which layer owns each operation, such as kernel TCP retransmission. Reuse existing diagrams when possible.

For file-backed operations, show user-space file descriptors for sockets, files and epoll with illustrative numbers. Start relevant arrows there. Draw thick dashed boundaries for system calls and for interrupts and DMA. Label crossings with the actual operation such as `read()`, `write()`, `fsync()` or `fork()`. Add a table of boundary, cost and system response. Highlight avoided crossings and their consequences. Define light and dark backgrounds with `--l-user`, `--l-kernel` and `--l-hw`.

## Scope and figures

Choose sequences, blocking timelines, value transformations or aligned comparisons. Avoid decoration and tangents. Use inline SVG with success, blocked and caution styles. Inspect a screenshot for overlap. Limit essential out-of-scope context to one line. Check facts against the specified source and configuration version. Label illustrative quantities as examples rather than measurements.
