# Change log

## Unreleased

- [Print complete evidence](evals/expanded/README.md#printed-evidence) in newly assembled pages. Long code lines wrap in print and named accordions return to their prior selection after preview.

- Align [team timing](evals/human/README.md#interpret-local-results) with the public duration limits. See exclusion counts and expand the previous medians for comparison. Accuracy and saved files are unchanged.

- Add [project-local installation](README.md#manual-installation) with `sh install.sh both --project DIRECTORY`. Unexpected arguments now fail before writing links. In temporary homes, the old command ignored the extra arguments and created three personal links. The new command created all three in the requested project and none in the home directory.

- [Alternate the starting condition](evals/human/README.md#small-teams-and-invitation-order) for team links. Local reports now show how many readers started with each version, including the subset with uninterrupted timing.

- Share the selected demo comparison, including the no-skill baseline. The [reload test](evals/disclosure/README.md#share-a-comparison) restored 20 of 20 document pairs, up from 10.

- Keep focused quiz answers clear of the sticky reading panel. [Keyboard checks](evals/human/README.md#keyboard-navigation) found 232 obscured focus positions before the fix and none after across four Chrome viewport sizes.

- [Check folded evidence](verification.md#check-expanded-evidence) in desktop, dark and phone layouts. Fix horizontal scrolling for long code in pre elements styled as code panels. [Replay the Spring example](evals/expanded/README.md).

- Check for missing default-view text with repeatable `--require-visible` literals. In a [Spring dispatch deep dive](evals/dispatch/README.md), naming the resolver and callback outside the code fold improved a model reader’s default score from 8/10 to 10/10. Full scores stayed at 10/10.

- Keep single-file explanations focused on one trace and its exceptions. [Five paired cases](evals/concise/README.md) used 23.7% fewer default words and 40.1% less generation cost at CLI list prices. Default reader scores stayed at 47/50 overall, with a missed FastAPI question.

- Follow a worked example before opening the evidence. [Compare previous and progressive outputs](evals/disclosure/README.md) on ten prompts. The timed test now uses the progressive revision with a separate result set.

- [Test reading time and accuracy](https://raw-anvil.github.io/reader-doc/study.html) on real code walkthroughs, individually or with a team. Developers can opt in to the [public comparison](https://raw-anvil.github.io/reader-doc/#community) or keep results local.

- Compare 54 documents across [three conditions](evals/frozen/README.md#three-conditions). The plain model was faster and cheaper. Both skill revisions produced more first-screen figures.
- Explore [20 real code walkthroughs](evals/source-lab/README.md) in the [interactive demo](https://raw-anvil.github.io/reader-doc/). The [separate reader model](evals/reader/README.md) showed no accuracy advantage for the skill.

- [Fixed comparison on 18 new prompts](evals/frozen/README.md) across nine document types. Generation costs fell 29.4% with 90/90 content checks in both groups. Published 60 automatic selection trials, including two misses and three false positives.

- Support Korean and English incident handoffs with variable event counts, explicit day offsets, proportional elapsed-time plots and a compact phone table.
- Document project and home installations and move optional verification details to a separate guide.
- Preserve the original incident renderer under evals/cost/archive for historical replay.

- Added local page assembly for explanations, proposals, deep dives and study guides. Added direct Markdown instructions for ADRs, runbooks, references and team messages.
- Moved line notes outside copied code and reduced repeated examples in study guides. Clarified how proposals and references should handle measured facts.
- The [eight-type comparison](evals/formats/README.md) reduced mean generation cost by 11.8% initially and 32.8% across the targeted revisions. The original deep dive and study results motivated follow-up runs. The revised text audit flagged two dynamically populated contents panels. Browser captures show both panels.
