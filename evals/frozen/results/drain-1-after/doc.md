# Runbook: compact offline test pool `blue`

**Use when:** disk usage on the offline test pool reaches 80%.

> **Warning:** compaction has no undo. You can abort only before you run `lab compact blue`.

- **Done when:** compaction has shown `free=40%`, and `blue` is resumed with status `ready`.
- **Duration:** unknown.
- **Test status:** **Untested.**
- **Escalation:** lab team.

## Before you start

You need lab operator access. Check it:

```sh
lab who
```

The expected output is not documented. If you cannot confirm that you have lab operator access, stop and contact the lab team.

## Procedure

### 1. Drain the pool

```sh
lab drain blue
```

### 2. Confirm that no work is active

```sh
lab status blue
```

**Continue only when the status shows `active=0`.**

### 3. Decide whether to compact

This is the last point where you can abort. To abort, go to [Abort before compaction](#abort-before-compaction).

### 4. Compact the pool

Confirm `active=0` again, then run:

```sh
lab compact blue
```

**Expected:** `free=40%`. If you do not see this value, stop and escalate to the lab team.

### 5. Resume the pool

```sh
lab resume blue
```

### 6. Verify the result

```sh
lab status blue
```

**Expected:** `ready`.

## Abort before compaction

Use this only if you have **not** run `lab compact blue`.

```sh
lab resume blue
lab status blue
```

**Expected:** `ready`. An abort does not compact the pool, so it does not resolve the disk usage.

## If something goes wrong

| What you see | What to do |
|---|---|
| `busy` | Wait 3 minutes, then retry the command that reported `busy`. |
| `busy` keeps returning | Escalate to the lab team. No retry limit is defined. |
| `active` is not `0` | Do not compact. Check status again later, or abort. Escalate if it does not reach `0`. |
| `free=40%` does not appear after compaction | Escalate to the lab team. Compaction cannot be undone. |
| Status is not `ready` after resume | Escalate to the lab team. |
