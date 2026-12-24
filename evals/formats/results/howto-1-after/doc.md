---
title: Rotate the api.internal certificate
type: runbook
tags:
  - runbook
  - certificates
status: untested
---

# Rotate the `api.internal` certificate

> [!summary] Act at the 14-day expiry alert
> Issue a 90-day certificate, verify it on staging, then push to production.
> **Done:** all six production servers show the new serial.
> **Risk:** this changes the production certificate. Rollback is allowed only before the old certificate expires.
> **Time:** production rollover takes about two minutes. Total procedure time is unknown.

```mermaid
flowchart TD
    A["Issue certificate"] --> B["Push to staging"]
    B --> C{"Staging shows<br/>new serial?"}
    C -- No --> X["Stop: do not push to prod"]
    C -- Yes --> D["Push to prod"]
    D --> E{"All six show<br/>new serial?"}
    E -- Yes --> F["Done"]
    E -- "Not yet" --> G["Allow about 2 minutes,<br/>then check again"]
    G --> E
```

## Before you start

You need deploy access and a `certctl` login. Check the login:

```sh
certctl whoami
```

Continue only if it shows the login you expect, with deploy access. If the output does not show access, confirm it separately.

## Procedure

Run these commands in a shell where `certctl` is logged in.

### 1. Record the current production certificate

```sh
certctl show api.internal --env prod
```

Record the **old serial** and **old expiry**. If the output has no expiry, get it from the alert or another trusted source. You need it to decide whether rollback is allowed.

### 2. Issue the new certificate

```sh
certctl issue api.internal --days 90
```

Record the **new serial**.

### 3. Push to staging

```sh
certctl push api.internal --env stag
```

### 4. Check staging

```sh
certctl show api.internal --env stag
```

> [!warning] Stop check
> Continue only if the staging serial matches the new serial from step 2.

### 5. Push to production

```sh
certctl push api.internal --env prod
```

The six servers roll over in about two minutes. **Mixed old and new serials are normal during this time.**

### 6. Verify production

```sh
certctl show api.internal --env prod
```

The rotation is complete only when **all six servers** show the new serial. If rollover is still in progress, wait and run the check again.

## Errors

| Error or symptom | Action |
|---|---|
| `lock held` | Another deploy is active. Wait five minutes, then retry the command that failed. |
| `chain incomplete` | Reissue with `--full-chain` (below). Record the replacement serial and repeat from step 3. |
| Staging serial does not match | Do not push to production. |
| Servers still mixed well after two minutes | Do not mark the rotation complete. Investigate, and consider rollback while the old certificate is still valid. |

Reissue command, combining the original issue command with the required flag:

```sh
certctl issue api.internal --days 90 --full-chain
```

## Rollback

> [!danger] Only before the old certificate expires
> Check the old expiry from step 1. If it has passed, do not run rollback.

```sh
certctl rollback api.internal --env prod
```

Then verify:

```sh
certctl show api.internal --env prod
```

Rollback is verified when all six servers show the **old serial** from step 1. Rollback duration is unknown.

## Escalation and test status

- **Escalation contact:** not specified.
- **Last tested:** Untested.
