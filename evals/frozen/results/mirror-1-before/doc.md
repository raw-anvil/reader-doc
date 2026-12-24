# ADR: Mirror the catalog hourly to reduce origin reads

**Status:** Accepted · **Date:** June 2 (year not recorded) · **Decision maker:** Dana

## Decision

We mirror the catalog hourly to reduce origin reads. We accept catalog data that is up to 60 minutes stale. Prices are the exception and are always read live.

## Context and criteria

The goal is to lower read load on the origin, the source the catalog is mirrored from. The options were judged on cost and delay.

| Test traffic | Before mirroring | After mirroring |
|---|---:|---:|
| Reads per second | 900 | 110 |

In the test, reads fell by 790 per second, or about 88%.

## Alternatives rejected

| Alternative | Why it was rejected |
|---|---|
| Live replica | Cost |
| Nightly dumps | Excessive delay |

## Consequences

| Benefit or cost | Why it is acceptable |
|---|---|
| **Benefit:** far fewer reads in test traffic | This is the goal of the decision. |
| **Cost:** catalog data can be up to 60 minutes old | This limit was accepted. |
| **Cost:** price reads cannot use the mirror | Prices stay live. |

## When to revisit

Revisit this decision if either condition applies:

- Origin reads exceed **250 per second**.
- Data must be **less than 10 minutes** old.
