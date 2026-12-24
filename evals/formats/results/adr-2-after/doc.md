# ADR: Index changed products in one-minute batches

**Decision:** Index changed products in one-minute batches instead of once per change event. In load testing, event indexing drove search p95 to 1.3 s. Batching gave 110 ms. We accept about a minute of staleness.

- **Status:** Accepted
- **Recorded:** 2026-12-24
- **Decision date:** Not recorded
- **Decider:** Not recorded

## Event indexing slows search during large changes

Sales change 300,000 products simultaneously. The May 2026 load test showed the effect of indexing each event.

| Measure | Baseline | Event indexing | Batching |
|---|---:|---:|---:|
| CPU | Not recorded | 95% | 60% |
| Search p95 latency | 90 ms | 1.3 s | 110 ms |

With batching, p95 latency remains 20 ms above the baseline.

## Alternatives did not fit the peak

| Option | Why rejected |
|---|---|
| Rate limiting | The backlog would be unpredictable. |
| Doubling capacity | It would add capacity for a five-minute peak. |

## Search data can be about a minute old

We accept this staleness in exchange for lower indexing load and search latency.

**Mitigation:** Recheck stock when products are displayed. This check covers stock; other indexed fields can remain stale.

## When to revisit

Revisit this decision if either condition applies:

- More than 1,000,000 products change simultaneously.
- About a minute of staleness becomes unacceptable.

## Implementation

No implementation links were recorded.
