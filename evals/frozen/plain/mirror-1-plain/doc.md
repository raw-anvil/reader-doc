# ADR: Hourly mirroring of the catalog

- **Status:** Accepted
- **Decision date:** June 2
- **Accepted by:** Dana

## Context

We want to reduce origin reads for the catalog.

## Decision

Mirror the catalog hourly.

- Catalog data may be up to 60 minutes stale.
- Prices are always read live.

## Evidence

| Test traffic | Reads per second |
| --- | --- |
| Before mirroring | 900 |
| After mirroring | 110 |

This is a reduction of 790 reads per second, or about 88%. These figures come from test traffic.

## Alternatives considered

| Alternative | Reason rejected |
| --- | --- |
| Live replica | Cost |
| Nightly dumps | Excessive delay |

## Consequences

- Origin reads are reduced.
- Consumers of the mirrored catalog must tolerate up to 60 minutes of staleness.
- Price reads do not use the mirror, so they continue to depend on the live source.

## Revisit triggers

Revisit this decision if either of the following occurs:

- Origin reads exceed 250 per second.
- Catalog freshness must be under 10 minutes.
