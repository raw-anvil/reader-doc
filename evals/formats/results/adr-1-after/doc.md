# ADR: Index changed products in one-minute batches

**Decision:** Index changed products in one-minute batches instead of once per change event. In the May 2026 load test, batching lowered CPU usage and search latency.

- **Status:** Accepted
- **Decision date:** Not recorded
- **Decider:** Not recorded

## Context

Sales change 300,000 products simultaneously. Event indexing drove CPU usage high and slowed search in the load test.

| Measure (May 2026 load test) | Event indexing | One-minute batches |
|---|---:|---:|
| CPU usage | 95% | 60% |
| Search p95 latency | 1.3 s | 110 ms |

Search p95 rose from 90 ms to 1.3 s under event indexing.

## Rejected options

| Option | Reason for rejection |
|---|---|
| Rate limiting | The backlog would be unpredictable. |
| Doubling capacity | The extra capacity would serve only a five-minute peak. |

## Consequences

- **Accepted cost:** Search data can be stale for about a minute.
- **Mitigation:** Stock is rechecked when a product is displayed.

## Revisit this decision if

- more than 1,000,000 products change simultaneously, or
- a one-minute delay becomes unacceptable.

## Implementation links

None recorded.
