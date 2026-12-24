# ADR: Index changed products in one-minute batches to protect search during sales

**Status:** Accepted · **Decision date:** Not recorded · **Decision maker:** Not recorded

## Decision

We index changed products in one-minute batches instead of once per change event. This protects search performance during sales, at the cost of search data being about a minute stale.

## Context

Sales change 300,000 products simultaneously. In a May 2026 load test, event-by-event indexing drove CPU to 95% and slowed search.

| Measure | Before the slowdown | Event indexing | Batch indexing |
|---|---:|---:|---:|
| CPU | Not recorded | 95% | 60% |
| Search p95 latency | 90 ms | 1.3 s | 110 ms |

*p95 latency: 95% of searches finish within this time.*

## Alternatives rejected

| Alternative | Why we rejected it |
|---|---|
| Rate-limit indexing | The backlog would be unpredictable. |
| Double capacity | It would add capacity to cover a five-minute peak. |

## Consequences

- **Benefit:** In the load test results, batching used less CPU than event indexing (60% vs. 95%) and had much lower search p95 latency (110 ms vs. 1.3 s).
- **Cost:** Search p95 with batching (110 ms) was still above the earlier 90 ms.
- **Accepted trade-off:** Indexed product data can be about a minute stale.
- **Safeguard:** Stock is rechecked when a product is displayed.

## When to revisit

Revisit this decision if either condition applies:

- More than 1,000,000 products change simultaneously.
- About a minute of staleness is no longer acceptable.
