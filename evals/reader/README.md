# Can another model answer questions from the documents?

A separate model answered ten questions per document on [five code paths](../source-lab/README.md). **We found no accuracy advantage for reader-doc.** The reader got 98/100 answers correct without the skill and 96/100 with it. This small test gives no estimate of human reading speed or understanding.

| Documents | Correct without | Correct with | Correct + matching quote without | Correct + matching quote with |
|---|---:|---:|---:|---:|
| Explanations | 48/50 | 48/50 | 48/50 | 48/50 |
| Deep dives | 50/50 | 48/50 | 49/50 | 48/50 |
| All | 98/100 | 96/100 | 97/100 | 96/100 |

## What went wrong?

- Both explanation groups had two abstentions on Spring. Both readers abstained on the listener method. One also abstained on dispatch without an executor, the other on how the missing type is resolved.
- The [Axios reader](answers/axios-deep-1-skill.json) quoted the counter starting at zero and selected 2. The [FastAPI reader](answers/fastapi-deep-1-skill.json) cited a filtered key when asked about the ordinary name field. Both scores stand. A wrong answer may be the reader's error.
- Matching a quote means a correct answer had a contiguous, case-sensitive passage of at least 12 characters in the extracted text after whitespace normalization. It does not establish that the quote logically supports the answer.

## Design

Claude Sonnet 5.6 generated the documents. Claude Haiku 5.5 answered questions with tools disabled in fresh sessions. These are different models from the same provider. No original source, answer key, prompt, arm label or counterpart document was provided to the reader. Identifiers, citations and writing style in the document can still reveal context. The model may know these projects from training.

The [50 source-based questions](quiz.txt) list the correct answer first in the fixture. The runner shuffles options deterministically by project before showing the same quiz to both conditions and both depths. The reader returns a letter and evidence or abstains. Each question is used four times. The 200 answers are correlated. One malformed response with a different number of answers was retried. A superseded source generation's quiz was excluded with its document. No valid answer was replaced based on score.

The reader receives text including SVG labels and code, without styles, scripts or spatial layout. This test cannot tell whether a diagram saves a human reader time. The high scores also leave little room for improvement. [Run the human study separately](../study/README.md).

## Replay

From the repository root, run `python3 evals/reader/reader.py` to validate the 20 document hashes, recompute answer and quote matches and print scores. [Original reader responses](answers) include per-call cost estimates. To repeat the study using paid model calls and a new output directory, run the following.

```sh
out=$(mktemp -d)
python3 evals/reader/reader.py --collect --out "$out"
python3 evals/reader/reader.py --out "$out"
```
