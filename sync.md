# Keep documents aligned with code

## Derived material

Rules, enum values, endpoints, configuration and signatures can be regenerated. Link to the source at a fixed SHA or give its path and describe it in one line. When readers need a list, provide a one-line extraction command you have tested. Include one to three representative examples and point to the full source. Avoid duplicating lists, counts and file hashes that quickly drift. Deep dives explicitly capture a versioned snapshot.

## Authored material

Record the assumptions behind decisions, boundaries, confusing examples and trade-offs. Say what would invalidate the reasoning. Renames, paths and counts rarely qualify.

## Observations

Time-bounded measurements such as query results and log counts belong in the document. Include the observation window and the command that produced them.

## Source line

Put `Based on <repo>@<short SHA> (<date>), sources <paths>` in the header, even for local repositories. Omit this for Slack, email and PR messages. Maintainers can check drift using `git diff <SHA>..HEAD -- <paths>`. Keep this maintenance step out of the reader’s instructions.
