# ADR: Bundle fonts locally to keep brand fonts available offline

**Status:** Accepted · **Date:** April 6 (year not recorded) · **Decision maker:** Inez

**Decision:** We bundle fonts locally in each package. This keeps brand fonts available without a network connection, at the cost of larger packages and release-bound font updates.

## Offline kiosks need brand fonts

The choice has to work offline and preserve brand fidelity.

| Offline kiosk trial measure | Result |
|---|---|
| Missing-font screens fixed | 18 out of 50 |
| Extra size per package | 320 KB |

## The alternatives failed on fidelity or offline use

| Alternative | Why it was rejected |
|---|---|
| System fonts | Lost brand fidelity |
| Remote CDN | Failed offline |

## We accept larger packages and slower font changes

- **Benefit:** The trial fixed missing fonts on 18 screens out of 50.
- **Package cost:** Each package grows by 320 KB. This is below the 500 KB level that triggers a review.
- **Update cost:** Changing a font now requires a release.

## Revisit on package growth or kiosk retirement

Reconsider this decision if either condition occurs:

- Package overhead exceeds 500 KB.
- Kiosks are retired.
