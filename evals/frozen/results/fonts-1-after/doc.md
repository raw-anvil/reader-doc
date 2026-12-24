# ADR: Bundle fonts locally

- **Status:** Accepted
- **Date:** April 6 (year not recorded)
- **Decider:** Inez

## Decision

We bundle fonts locally in each package. In the offline kiosk trial, this fixed 18 missing-font screens out of 50, at a cost of 320 KB extra per package.

## Local bundling meets the offline and brand needs

| Option | Outcome | Verdict |
|---|---|---|
| Bundle fonts locally | Fixed 18 missing-font screens out of 50; adds 320 KB per package | Accepted |
| Use system fonts | Lost brand fidelity | Rejected |
| Load fonts from a remote CDN | Failed offline | Rejected |

## Consequences

- **Package size:** Each package carries 320 KB of extra data.
- **Font updates:** Changing a font now requires a release.

## Revisit this decision if

- Package overhead exceeds 500 KB. The recorded overhead is 320 KB, which leaves 180 KB before this threshold.
- Kiosks are retired.
