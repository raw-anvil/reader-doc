# Optional source verification

For HTML with a reviewer-supplied claim file, use `python3 scripts/review.py report.html claims.json fresh-output-dir` from the skill directory. For timelines with a supplied event mapping, add `--timeline events.json` and inspect any missing or conflicting event times. For supplied quantity, cause or certainty mappings, add `--bindings bindings.json`. Compare conflicting excerpts against the source. Missing evidence may indicate unfamiliar wording. Read review.json and fix verified defects in a copy. Recheck the entire document after each edit. Stop after two unsuccessful revisions and report unresolved items. Preserve the original. See [verification examples](evals/paired/README.md) for optional paid automation. A passing pattern check still needs a meaning check.

## Check the default reading path

For a trusted HTML file, pass each essential call or condition as a literal to the browser checker. For example, run the following from the skill directory with Chrome and Node.js 22+ installed.

```sh
node scripts/check.mjs doc.html --out shots --require-visible 'resolveType' --require-visible 'listener.handle'
```

Choose text from the actual source. The check searches the whole rendered body in light, dark and phone layouts before any folds are opened. It includes summaries and initially open evidence. It matches case-sensitive substrings after normalizing whitespace. A match does not establish correct meaning, first-screen placement or contrast. Review each claim in context. If an essential call appears only in collapsed code, add it to the visible trace and check again.

## Check expanded evidence

Run `node scripts/check.mjs doc.html --expanded --out shots` on trusted pages with native details sections. The checker saves the original views first. For each layout with closed evidence, it then opens all content folds together in the temporary browser and repeats the layout checks. It uses the first main element, falling back to the body, and skips navigation and the template sidebar. It temporarily removes accordion group names so nested and grouped sections can open together. The saved document stays unchanged.

Look for `light-expanded`, `dark-expanded` and `phone-expanded` in filenames and JSON. Required literals apply only to the default views. An expanded layout error still fails the command. The combined view tests content layout. Check individual accordion interactions separately if they depend on scripts or animation.
