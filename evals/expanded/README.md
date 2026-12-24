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

## Printed evidence

A scrollable excerpt can still lose its right edge on paper. Also, opening one member of a named accordion closes the previous member. The template now wraps code for print, temporarily removes the group names, opens all evidence and restores the original selection and groups after preview.

We printed the same saved Spring body and a separate three-panel test in headless Chrome on A4 with 12 mm margins. An excerpt counts if its entire text appears in the PDF after removing whitespace from both strings.

| Check | [Previous template](https://github.com/raw-anvil/reader-doc/blob/9c5d60d/templates/page.html) | Updated |
|---|---:|---:|
| Complete Spring excerpts | 0/5 | 5/5 |
| Complete synthetic accordion excerpts | 0/3 | 3/3 |
| Original accordion selection restored after printing | No | Yes |

With Chrome and Poppler’s `pdftotext` installed, run `python3 evals/expanded/print.py --replay` to check the two PDFs. Omit `--replay` for the synthetic fixture alone. The regular Chrome check also exercises two print-preview cycles and verifies restoration. Print wrapping can add pages and split identifiers. Text extraction does not verify indentation, visual placement or other browsers. Existing generated files keep their original template.
