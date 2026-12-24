# ADR: Mirror the catalog hourly to reduce origin reads

- **Status:** Accepted
- **Date:** June 2
- **Decider:** Dana

## Decision

Mirror the catalog hourly to reduce origin reads. Catalog data may be up to 60 minutes stale. Prices are always read live.

## Origin reads fell in test traffic

| Measure | Before mirroring | After mirroring |
|---|---:|---:|
| Origin reads per second, test traffic | 900 | 110 |

That is 790 fewer reads per second, a reduction of about 88%. These figures come from test traffic, not a production measurement.

## Alternatives cost too much or were too slow

| Option | Outcome | Reason |
|---|---|---|
| Hourly mirroring | Accepted | Reduces origin reads within the accepted staleness limit |
| Live replica | Rejected | Cost |
| Nightly dumps | Rejected | Excessive delay |

## Catalog staleness is the accepted cost

- **Accepted:** catalog data up to 60 minutes old.
- **Exception:** prices do not use mirrored data. They are always read live.

## When to revisit

Revisit this decision if either condition applies:

- Origin reads exceed 250 per second.
- Catalog freshness must be under 10 minutes.
