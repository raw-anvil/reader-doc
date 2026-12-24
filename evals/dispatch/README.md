# Can readers find both calls without opening the implementation?

The [original Spring deep dive](../disclosure/results/spring-deep-1-after/doc.html) placed both the default type resolver and the listener callback inside folded Java code. A reader model abstained on both questions with the folds closed. We changed the deep dive outline and reran the same prompt. The first revision exposed the callback but still used “resolve type” for the other call. The second asks for the exact resolver from the default branch and adds a literal check.

| Revision | Visible calls | Default words | Default quiz | Full quiz | Generation USD |
|---|---:|---:|---:|---:|---:|
| Original 2a5bf29 | 0/2 | 1,399 | 8/10 | 10/10 | 0.499 |
| [Call path](first/results/spring-deep-1-after/doc.html) 37749e6 | 1/2 | 1,190 | 9/10 | 10/10 | 0.257 |
| [Explicit resolver](results/spring-deep-1-after/doc.html) 1523466 | 2/2 | 1,268 | 10/10 | 10/10 | 0.261 |

The optional browser check flagged both names on the original page, only the resolver on the intermediate page and neither on the final page. All three layouts agreed. The final run used more visible words than the intermediate run. The timed study still uses its frozen pages.

## Method

One known failure case, three independent generations. We reused the recorded baseline. Both new runs used the same [source and prompt](../source-lab/run.py), Claude Sonnet 5.6 and tool restrictions. Claude Haiku 5.5 answered the [same quiz](../reader/quiz.txt) from the default and full text separately. The first follow-up needed a repeat of the reader step after invalid response formatting. Costs use generation list prices only. The generator could not run Chrome with the benchmark tool permissions. Browser checks ran separately. A literal match cannot establish correctness and these single runs do not estimate human reading speed.

## Reproduce

Run from the repository root. Offline checks verify input and output digests, source reads, grading and the default text of the final result.

```sh
python3 evals/dispatch/replay.py
python3 evals/dispatch/visible.py
```

Review generated pages before opening them. With Chrome and Node 22+, compare the saved files by substituting each path below.

```sh
node scripts/check.mjs evals/dispatch/results/spring-deep-1-after/doc.html \
  --out shots/dispatch --require-visible ResolvableType.forInstance \
  --require-visible onApplicationEvent
```

For a paid rerun, use an isolated full checkout with both skill revisions and Claude Code configured. Move the first, results and answers directories aside. Run the replay script with `--generate` followed by `--collect`. See the [source notices](../source-lab/licenses).
