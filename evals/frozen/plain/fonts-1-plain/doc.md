# ADR: Bundle fonts locally

- **Status:** Accepted
- **Date:** 2026-04-06
- **Decider:** Inez

## Context

Kiosks must be able to render screens offline with the correct fonts, while preserving brand fidelity. Missing fonts affected screens in this setting.

## Decision

We will bundle fonts locally in each package.

## Evidence

An offline kiosk trial of local bundling fixed 18 missing-font screens out of 50. The cost was 320 KB of extra size per package.

## Alternatives considered

| Option | Outcome |
| --- | --- |
| System fonts | Rejected: lost brand fidelity. |
| Remote CDN | Rejected: failed offline. |

## Consequences

**Positive**

- Fonts ship with the package, so they do not depend on a network connection.
- Brand fonts are retained instead of being replaced by system fonts.

**Negative**

- Each package grows by 320 KB.
- Font updates now require a release.

## Revisit criteria

Revisit this decision if either of the following occurs:

- Package overhead from bundled fonts exceeds 500 KB.
- Kiosks are retired.
