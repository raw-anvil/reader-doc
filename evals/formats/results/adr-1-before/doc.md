# Index changed products in minute batches to protect search during sales

**Status:** Accepted · **Recorded:** 2026-12-24 · **Decision date:** unknown · **Decision maker:** unknown

## Decision

We index changed products in one-minute batches instead of once per change event. This limits the impact of sale-time changes on search, at the cost of about a minute of index staleness.

## Context

Sales change 300,000 products simultaneously. A load test in May 2026 compared the two approaches.

| Measure | Per-event indexing | Minute batching |
|---|---|---|
| CPU | 95% | 60% |
| Search p95 latency | 1.3 s | 110 ms |

With per-event indexing, search p95 rose from 90 ms to 1.3 s.

## Alternatives rejected

| Alternative | Why it was rejected |
|---|---|
| Rate limiting | The backlog would be unpredictable. |
| Doubling capacity | It would double capacity to cover a five-minute peak. |

## Consequences

**Benefits**

- CPU was 35 percentage points lower with batching than with per-event indexing.
- Search p95 was 110 ms instead of 1.3 s. This is still 20 ms above the 90 ms starting point.

**Costs**

- The search index can be about a minute out of date. We accept this delay.
- Stock must be rechecked at display time because the indexed value may be stale.

## When to revisit

Revisit this decision if either condition occurs:

- More than 1,000,000 products change simultaneously.
- About a minute of staleness becomes unacceptable.
