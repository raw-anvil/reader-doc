# Layout defects inside closed evidence

The [Spring deep dive](../dispatch/results/spring-deep-1-after/doc.html) used the code panel class directly on five preformatted excerpts. The panel's hidden overflow overrode the scrolling rule on each excerpt. A closed-page check passed even though readers could not reach the end of long lines after opening the evidence.

We replayed the saved Claude Sonnet 5.6 [body](../dispatch/results/spring-deep-1-after/body.html) with the updated template and checked that the main HTML remained identical. The table counts clipped code blocks in Chrome. The same five blocks are measured at three layouts.

| View | Original template | Updated template |
|---|---:|---:|
| Light, dark or phone, default | 0 | 0 |
| Light, expanded | 5 | 0 |
| Dark, expanded | 5 | 0 |
| Phone, expanded | 5 | 0 |

No new model generation or reader trial was needed for this rendering change. The archive and human study are unchanged. These checks do not measure comprehension.

Run `python3 evals/expanded/check.py` for the trusted synthetic fixture. It covers nested disclosures, named accordions, a hidden placeholder, clipping, a scrollable code example and a page without evidence. To replay the actual saved document as well, review its HTML and scripts first, then run `python3 evals/expanded/check.py --replay` from the repository root with Node 22+ and Chrome. See [usage and limitations](../../verification.md#check-expanded-evidence).
