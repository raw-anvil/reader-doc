---
title: Rotate the api.internal certificate
type: runbook
service: api.internal
status: untested
tags:
  - runbook
  - certificate
---

# Rotate the api.internal certificate

> [!summary]
> **When:** the 14-day certificate alert fires.
> **Do:** issue a 90-day certificate, check it on staging (`stag`), then push to production (`prod`).
> **Done:** all six production servers show the new serial.
> **Rollback limit:** only **before the old certificate expires**.
> **Last tested:** Untested.

Server rollover takes about two minutes. The duration of the whole procedure is unknown.

## Before you start

You need deploy access and a `certctl` login. Check the login:

```sh
certctl whoami
```

Continue only if it shows you are logged in with the account that has deploy access.

Record the current production serial and expiry, so you can verify a rollback and know its deadline:

```sh
certctl show api.internal --env prod
```

- Old serial: `________`
- Old expiry (with time zone): `________`

If you cannot get both values from this output, find them before changing anything.

## Rotate

### 1. Issue the certificate

```sh
certctl issue api.internal --days 90
```

- New serial: `________`

### 2. Push to staging

```sh
certctl push api.internal --env stag
```

### 3. Check staging

```sh
certctl show api.internal --env stag
```

> [!warning] Stop check
> Continue only if staging shows the **new serial** from step 1.

### 4. Push to production

```sh
certctl push api.internal --env prod
```

Six servers roll over in about two minutes. **Mixed old and new serials are normal during this time.**

### 5. Verify production

```sh
certctl show api.internal --env prod
```

- [ ] All **six** servers show the new serial.

If servers are still mixed well after two minutes, the rotation is not complete. Check the rollback deadline and decide whether to roll back.

## Roll back

> [!danger] Check the old expiry first
> Roll back only if the old certificate has **not expired**.

```sh
certctl rollback api.internal --env prod
```

Verify the result:

```sh
certctl show api.internal --env prod
```

Expected: all six servers show the old serial. Rollback duration is unknown.

## Errors

| Error | Action |
|---|---|
| `lock held` | Another deploy is active. Wait five minutes, then retry the same command. |
| `chain incomplete` | Reissue with `--full-chain` (command below). Record the new serial, then repeat from step 2. |

```sh
certctl issue api.internal --days 90 --full-chain
```

## Escalation

Contact and channel: **unknown**. Fill this in before relying on the runbook.
