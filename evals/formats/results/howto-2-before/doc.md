---
type: runbook
date: 2026-12-24
sources: Procedure notes supplied by the requester
tags: [runbook, certificate]
---

# Rotate the `api.internal` certificate at the 14-day alert

> [!summary]
> **When:** the 14-day expiry alert fires for `api.internal`.
> **If you do nothing:** the current certificate expires.
> **Done when:** all six prod servers show the new serial.
> **Status:** Untested. Total duration unknown; the prod rollover takes about two minutes.

```mermaid
flowchart TD
    A["Check access"] --> B["Issue 90-day cert<br/>note new serial"]
    B --> C["Push to stag"]
    C --> D{"Stag shows<br/>new serial?"}
    D -->|no| X["Stop: do not push to prod"]
    D -->|yes| E["Push to prod"]
    E --> F["Six servers roll over<br/>about 2 min, mixed serials normal"]
    F --> G["Done: all six show new serial"]
```

## Before you start

You need deploy access and a `certctl` login. In your terminal, run:

```sh
certctl whoami
```

Check that it succeeds and shows your login.

Record the serial prod uses now. You need it to verify a rollback.

```sh
certctl show api.internal --env prod
```

**Old serial:** `________`  **Old expiry:** `________`

## Steps

### 1. Issue the new certificate

```sh
certctl issue api.internal --days 90
```

**Success:** a certificate is issued. Record its serial.

**New serial:** `________`

### 2. Push to staging

```sh
certctl push api.internal --env stag
```

### 3. Check the staging serial

```sh
certctl show api.internal --env stag
```

**Success:** the serial matches the new serial.

> [!warning] Stop and check before prod
> Continue only if staging shows the new serial. Check that the old expiry has not passed, or rollback will not be available.

### 4. Push to production

```sh
certctl push api.internal --env prod
```

Six servers roll over in about two minutes. **Mixed old and new serials are normal during this time.**

### 5. Verify all six servers

```sh
certctl show api.internal --env prod
```

**Success:** all six servers show the new serial. One updated server is not enough.

## Rollback: only before the old certificate expires

> [!danger]
> Do not run this after the old expiry.

```sh
certctl rollback api.internal --env prod
```

Verify with:

```sh
certctl show api.internal --env prod
```

**Success:** all six servers show the old serial.

## Errors

| Error | Action |
|---|---|
| `lock held` | Another deploy is active. Wait five minutes, then retry the same command. |
| `chain incomplete` | Reissue with `--full-chain` (below). Record the new serial, then repeat from step 2. |

```sh
certctl issue api.internal --days 90 --full-chain
```

**Escalation:** owner unassigned. This includes a staging serial that does not match, or prod serials still mixed well after two minutes.
