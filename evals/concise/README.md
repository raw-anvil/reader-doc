# Shorter single-file explanations

The [disclosure experiment](../disclosure/README.md) increased the default text of short explanations. We tried a tighter trace, a table only for branches left out of the figure, and a single expandable source map. This follow-up covers explanations only. The live demo remains a frozen comparison of the earlier revisions.

## Five paired prompts

| Measure | Progressive | Concise |
|---|---:|---:|
| Default words | 4,146 | 3,165 |
| All words | 5,017 | 3,458 |
| Default model quiz | 47/50 | 47/50 |
| Full model quiz | 47/50 | 48/50 |
| Output tokens | 75,064 | 39,360 |
| Sum of generation times | 456.3 s | 288.3 s |
| Generation list price | $1.632 | $0.978 |

Default text fell 23.7% and estimated generation cost fell 40.1%. All five pages shortened, though each still exceeded the suggested 500 visible words when counting diagram labels, code and citations. The default FastAPI reader missed one question about the name field despite the visible output containing Ada. The Spring reader recovered one default answer but still missed two method names in both views.

## Dispatch follow-up

The first Spring result omitted the receiving callback even from the source map. We added a dispatch-specific instruction to trace an event with no explicit type and name the resolving call and callback. We reran only Spring and kept the first result above.

The [new Spring page](dispatch/results/spring-explain-1-after/doc.html) names both calls in the default view. Default and full scores went from 8/10 each to 10/10 each. Default words went from 724 to 657 and generation cost went from $0.201 to $0.190. This targeted check reuses a known failure case. It is separate from the five-pair comparison.

## Reproduce

The baseline reuses the five recorded explanation runs from revision 2a5bf29. Revision fdee448 generated five new pages. Revision c8b8e87 is the dispatch follow-up. Each used the same [pinned files](../source-lab/projects.json), prompt bytes, Claude Sonnet 5.6 generator and Claude Haiku 5.5 reader with [unchanged questions](../reader/quiz.txt). The first React attempt did not produce a page. The first dispatch follow-up had no recorded source Read. Both were retried unchanged. The initial Axios run recorded a source Read and skill invocation but no separate outline Read, so the observed change cannot be attributed solely to the outline. Only completed generations are included in the costs. Reader calls and failed attempts are excluded. Single generations with different run times and cache use do not establish general savings or human comprehension.

From the root, run `python3 evals/concise/compare.py` to verify the saved runs, reader inputs and scores. For a paid rerun in a trusted disposable checkout with full Git history, move results, answers and dispatch out of this folder first. Use `--generate` followed by `--collect`. Review raw HTML before opening. See [source licenses](../source-lab/licenses).
