# What happens to C when A fails?

[**p-limit**](https://github.com/sindresorhus/p-limit/tree/a8a6fbec4e0e866d6d779b10889bb4f5567e70eb) runs asynchronous functions with a concurrency cap. Give it two slots, submit A, B and C in order, then reject A while B is still running.

**C starts in the freed slot. A’s caller gets the original error.** In our [Node.js check](trace.mjs), C had already started by the time the caller’s rejection handler ran. B was still in flight.

We gave Claude Sonnet 5.6 this case four times. For each audience, both sessions received the same prompt and the same source files. Only one session had reader-doc. Choose a screenshot to enlarge it or download the complete HTML and open it locally.

## 1. Explain the code to a newcomer

[Exact prompt](explain.txt) · [Source of the handoff](https://github.com/sindresorhus/p-limit/blob/a8a6fbec4e0e866d6d779b10889bb4f5567e70eb/index.js#L19-L64)

| Without reader-doc | With reader-doc |
|---|---|
| [![First screen without reader-doc](explain-without.png)](explain-without.png) | [![First screen with reader-doc](explain-with.png)](explain-with.png) |
| [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/p-limit/explain-without.html) · [Source](explain-without.html) | [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/p-limit/explain-with.html) · [Source](explain-with.html) |

Both answers explain the rejection up front. The baseline opens with three bullets, including why a caller’s catch handler is too late to stop C. The skill version puts the outcome in the title and draws the handoff between the caller, limiter and three tasks. Follow the arrow to C while B’s line stays open.

## 2. Trace the internals as a maintainer

[Exact prompt](deep.txt) · [Queue clearing and concurrency setter](https://github.com/sindresorhus/p-limit/blob/a8a6fbec4e0e866d6d779b10889bb4f5567e70eb/index.js#L77-L105)

| Without reader-doc | With reader-doc |
|---|---|
| [![First screen without reader-doc](deep-without.png)](deep-without.png) | [![First screen with reader-doc](deep-with.png)](deep-with.png) |
| [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/p-limit/deep-without.html) · [Source](deep-without.html) | [Download HTML](https://github.com/raw-anvil/reader-doc/raw/refs/heads/main/examples/p-limit/deep-with.html) · [Source](deep-with.html) |

Both versions cover promise scheduling, both clearing modes and a changing concurrency cap. The baseline starts with its assumptions and a compact index, then walks through eight sections. The skill version starts with a four-lane timeline and a sidebar of questions. The dotted markers separate two events that are easy to conflate. C starts first, then A’s caller handles the rejection.

For a concrete maintenance question, find where the limiter reserves a slot. In [resumeNext](https://github.com/sindresorhus/p-limit/blob/a8a6fbec4e0e866d6d779b10889bb4f5567e70eb/index.js#L19-L25), the counter increments before the queued resolver runs. The task body runs later via [a promise reaction](https://github.com/sindresorhus/p-limit/blob/a8a6fbec4e0e866d6d779b10889bb4f5567e70eb/index.js#L50-L64). This explains why two slots can be occupied before either task body starts.

## Check the explanations against the code

| Try this | What the [executable check](trace.mjs) observed |
|---|---|
| Submit all three tasks synchronously | Two slots are occupied and one task is pending before any task body runs. |
| Reject A while holding B open | C runs and A’s caller receives the same error object. |
| Clear a waiting task with default settings | The waiting task’s promise is still pending after the active task finishes. |
| Clear it with `rejectOnClear: true` | The waiting promise rejects with `AbortError`. |
| Raise concurrency from 1 to 2 | The second slot fills asynchronously. |
| Lower it from 2 to 1 | Both active tasks continue. The third waits until both have finished. |

## What the runs measured

| Audience | Skill invoked | Generation time | SVG figures | Figure on first screen |
|---|---|---:|---:|---|
| Explain | No | 69.0 s | 0 | No |
| Explain | Yes | 81.5 s | 1 | Yes |
| Deep | No | 102.8 s | 0 | No |
| Deep | Yes | 169.1 s | 2 | Yes |

Each row is one Claude Code session. Timing comes from the CLI and figure counts from our browser checker at 1280 × 800. These measurements describe the outputs and generation time. They do not measure comprehension or average performance.

The checker reported no layout errors or warnings across the four pages in desktop light, desktop dark and phone-width views. The skill-enabled deep dive took about 66 seconds longer to generate.

## How we kept the comparison fair

- We pinned p-limit 7.3.3 at [a8a6fbe](https://github.com/sindresorhus/p-limit/tree/a8a6fbec4e0e866d6d779b10889bb4f5567e70eb) and [reader-doc at 8f4a4f1](https://github.com/raw-anvil/reader-doc/tree/8f4a4f1b31c9c83d36810a28c8ed83a1702ba7fc). All four sessions read the implementation and tests.
- Within each pair the prompts were byte-identical, including the conditional instruction to invoke reader-doc if available. The two audiences have different prompts. The model ID and allowed tools stayed fixed.
- The logs show a reader-doc invocation and a read of the matching outline in each enabled session. Neither baseline invoked the skill. The generator had file tools only. We ran the independent Node.js assertions and browser checks separately.
- We preserved the four HTML files byte for byte under descriptive names. The [run records](runs.json) contain input and output hashes, selected tool calls and layout checks. The screenshots show the first viewport without retouching.

[Reproduce the comparison](reproduce.md) · [All examples](../README.md) · [Install reader-doc](../../README.md#install)

Code excerpts are from p-limit, copyright Sindre Sorhus, distributed under its [MIT license](LICENSE-p-limit).
