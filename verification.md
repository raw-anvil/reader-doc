# Optional source verification

For HTML with a reviewer-supplied claim file, use `python3 scripts/review.py report.html claims.json fresh-output-dir` from the skill directory. For timelines with a supplied event mapping, add `--timeline events.json` and inspect any missing or conflicting event times. For supplied quantity, cause or certainty mappings, add `--bindings bindings.json`. Compare conflicting excerpts against the source. Missing evidence may indicate unfamiliar wording. Read review.json and fix verified defects in a copy. Recheck the entire document after each edit. Stop after two unsuccessful revisions and report unresolved items. Preserve the original. See [verification examples](evals/paired/README.md) for optional paid automation. A passing pattern check still needs a meaning check.

## Check the default reading path

For a trusted HTML file, pass each essential call or condition as a literal to the browser checker. For example, run the following from the skill directory with Chrome and Node.js 22+ installed.

```sh
node scripts/check.mjs doc.html --out shots --require-visible 'resolveType' --require-visible 'listener.handle'
```

Choose text from the actual source. The check searches the whole rendered body in light, dark and phone layouts before any folds are opened. It includes summaries and initially open evidence. It matches case-sensitive substrings after normalizing whitespace. A match does not establish correct meaning, first-screen placement or contrast. Review each claim in context. If an essential call appears only in collapsed code, add it to the visible trace and check again.
