---
type: runbook
date: 2026-12-24
sources:
  - Procedure notes supplied by the requester
tested: Untested
---

# Rotate the `api.internal` certificate

> [!summary]
> - **When:** the 14-day certificate expiry alert fires.
> - **If you do nothing:** the old certificate expires. Expect TLS connections to `api.internal` to fail.
> - **Done:** all six production servers show the new serial.
> - **Duration:** total unknown. The production rollover takes about two minutes.

```mermaid
flowchart TD
    A["Check access and record old serial"] --> B["Issue 90-day certificate and record new serial"]
    B --> C["Push to stag"]
    C --> D{"stag shows new serial?"}
    D -- "no" --> X["Stop: do not push to prod"]
    D -- "yes" --> E["Push to prod: mixed serials for about 2 min"]
    E --> F{"All six show new serial?"}
    F -- "yes" --> G["Done"]
    F -- "no, after rollover" --> H["Investigate; roll back only before old expiry"]
```

## Before you start

You need deploy access and a `certctl` login. Check the login:

```sh
certctl whoami
```

Continue only if it shows that you are logged in with the expected identity. This command may not prove you have deploy access, so confirm that too.

## Steps

Run all commands from a terminal with `certctl` logged in.

### 1. Record the current production certificate

```sh
certctl show api.internal --env prod
```

Save the **old serial** and **old expiry**. If the output has no expiry, get it from the alert. You need both for rollback.

### 2. Issue the new certificate

```sh
certctl issue api.internal --days 90
```

Save the **new serial**.

### 3. Push to staging

```sh
certctl push api.internal --env stag
```

### 4. Check staging

```sh
certctl show api.internal --env stag
```

Success: the serial matches the **new serial**.

### 5. Push to production

> [!warning] Stop and check
> Staging must show the new serial. You must have the old serial and old expiry saved.

```sh
certctl push api.internal --env prod
```

The six servers roll over in about two minutes. **Mixed old and new serials are normal during this time.**

### 6. Verify production

```sh
certctl show api.internal --env prod
```

Success: **all six servers** show the new serial. If some still show the old serial, wait for the two-minute rollover and run the command again.

## Errors

| Message | Meaning | Action |
|---|---|---|
| `lock held` | Another deploy is active. | Wait five minutes, then retry the same command. |
| `chain incomplete` | The certificate chain is incomplete. | Reissue with `--full-chain` (below). |

For `chain incomplete`:

```sh
certctl issue api.internal --days 90 --full-chain
```

Save the replacement serial as the **new serial**. Repeat steps 3–6, including the staging check.

## Rollback

> [!danger] Only before the old certificate expires
> Check the saved old expiry first. After that time, do not run this command.

```sh
certctl rollback api.internal --env prod
```

Then verify:

```sh
certctl show api.internal --env prod
```

Success: all six servers show the **old serial**. Rollback duration is unknown. A rollback leaves the expiry problem unresolved, so the certificate still needs rotating before the old expiry.

## Escalation

**Unassigned.** No contact or owner is defined for persistent lock errors, a failed staging check, servers that do not update, or problems after the old expiry.
