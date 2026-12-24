# Read the same code with and without reader-doc

Each project contributes one specific implementation question, asked once as an introduction and once as a maintainer deep dive. Open the saved HTML in a browser after inspecting it. The files are unedited model output and may contain mistakes. Each row links to the exact source, then to the plain and skill versions.

| Pinned source | Focus | Explanation | Deep dive |
|---|---|---|---|
| [facebook/react @ 599f5cd0](https://github.com/facebook/react/blob/599f5cd016e136d27f191af4312be13d20284397/packages/react/src/ReactLazy.js) | ReactLazy.js | [plain](results/react-explain-1-plain/doc.html) · [skill](results/react-explain-1-skill/doc.html) | [plain](results/react-deep-1-plain/doc.html) · [skill](results/react-deep-1-skill/doc.html) |
| [spring-projects/spring-framework @ 2bbe61d1](https://github.com/spring-projects/spring-framework/blob/2bbe61d11c6cd7560dfcb4e71f9566f240813769/spring-context/src/main/java/org/springframework/context/event/SimpleApplicationEventMulticaster.java) | SimpleApplicationEventMulticaster.java | [plain](results/spring-explain-1-plain/doc.html) · [skill](results/spring-explain-1-skill/doc.html) | [plain](results/spring-deep-1-plain/doc.html) · [skill](results/spring-deep-1-skill/doc.html) |
| [apache/kafka @ 23980af5](https://github.com/apache/kafka/blob/23980af5305176db9cce9df172c5f9b9a91c0c9b/clients/src/main/java/org/apache/kafka/common/utils/internals/ExponentialBackoff.java) | ExponentialBackoff.java | [plain](results/kafka-explain-1-plain/doc.html) · [skill](results/kafka-explain-1-skill/doc.html) | [plain](results/kafka-deep-1-plain/doc.html) · [skill](results/kafka-deep-1-skill/doc.html) |
| [fastapi/fastapi @ 1144dfe8](https://github.com/fastapi/fastapi/blob/1144dfe85ab9b97d902588e1da50099c620b9a8a/fastapi/encoders.py) | encoders.py | [plain](results/fastapi-explain-1-plain/doc.html) · [skill](results/fastapi-explain-1-skill/doc.html) | [plain](results/fastapi-deep-1-plain/doc.html) · [skill](results/fastapi-deep-1-skill/doc.html) |
| [axios/axios @ c044b62e](https://github.com/axios/axios/blob/c044b62edc4eca49a19928a12cd480d706054e9f/lib/core/InterceptorManager.js) | InterceptorManager.js | [plain](results/axios-explain-1-plain/doc.html) · [skill](results/axios-explain-1-skill/doc.html) | [plain](results/axios-deep-1-plain/doc.html) · [skill](results/axios-deep-1-skill/doc.html) |

## Results

| Observed in 10 matched pairs | Plain | With reader-doc |
|---|---:|---:|
| Recorded source Read | 10/10 | 10/10 |
| First desktop viewport with a figure | 0/10 | 10/10 |
| HTML free of detected layout errors | 7/10 | 10/10 |
| Mean generation USD at CLI list prices | $0.2049 | $0.2553 |

The skill cost 24.6% more per completed generation. The two plain Spring pages and the plain Kafka deep dive overflowed on a phone. Each document directory includes its generation and layout records. The layout checks measure visibility, not comprehension.

## Design and limitations

- [Five tasks and immutable source hashes](projects.json) and [prompt builder](run.py). Explanations and deep dives have different audiences. The two arms of each pair receive identical prompt bytes, including the conditional instruction to invoke the skill if available.
- Each run downloads the same pinned source for the pair. The runner checks its SHA-256 and gives each session a separate copy. Only one file from each project is present. These are static code readings, not execution tests or claims about the whole project. See [upstream licenses and notices](licenses) for the quoted code. The surrounding prose and diagrams were generated for this comparison.
- Claude Code 2.1.358, Claude Sonnet 5.6, project settings only, matching tools and command permissions. The skill revision is d04e768. Every reported run must have an observed Read call on the named source and the expected skill call count. A Read event alone does not establish understanding. Opening figures and layout are checked separately in Chrome. The checker cannot validate arrow semantics.
- The first batch had four incomplete records (both React explanations, plain Axios explanation and skill Axios deep dive). A Kafka explanation had no source Read record. We retried those conditions with unchanged inputs. The plain Axios explanation repeatedly failed to produce HTML. The last failure reported trying to download an already local file. We added an explicit local Read instruction to **both** Axios explanation prompts and reran that pair. Only completed runs with observed source reads enter the comparison. Generation estimates exclude failed attempts and auxiliary evaluation calls. A single pair per project and audience cannot establish broad effects.

## Replay

Run from the repository root. The first command checks all recorded pairs without paid calls.

```sh
python3 evals/source-lab/score.py
```

Fresh collection makes **20 paid generation calls** with Claude Code and requests the pinned sources from GitHub. Use an isolated environment and review sources first. Resume missing runs with the same destination. If a completed record lacks a source Read, archive that directory separately before retrying. Inspect generated HTML before using Chrome.

```sh
tmp=$(mktemp -d)
python3 evals/source-lab/run.py "$tmp/results"
# Inspect the HTML.
python3 evals/source-lab/score.py --root "$tmp/results" --shots "$tmp/shots"
python3 evals/source-lab/score.py --root "$tmp/results"
```

## Interactive comparison

[Open the live demo](https://raw-anvil.github.io/reader-doc/). The preview bundle is generated from these recorded files with scripts removed, external links disabled and empty dynamic navigation hidden. The original outputs remain available here. The preview uses sandboxed frames and a restrictive content security policy. No model or analytics service is called.

After reviewing any changes to the archive, regenerate with `python3 evals/source-lab/build.py`. Run `python3 -m http.server 8000 --bind 127.0.0.1 -d docs` from the repository root to preview locally. GitHub Pages serves the docs directory on main.
