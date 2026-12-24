# Compact the `blue` offline test pool at 80% disk usage

> **Untested.** This procedure has no recorded test run.

- **When to act:** disk usage on the offline test pool reaches 80%.
- **Finished state:** compaction shows `free=40%`, and pool `blue` is `ready` after resuming.
- **Point of no return:** there is no undo once compaction starts.
- **Escalation:** contact the lab team.

## Before you start

You need lab operator access. Run every `lab` command below from a session with that access.

## Steps

**1. Run the initial check.**

```sh
lab who
```

Review the output before continuing. The expected output is not documented. If you cannot confirm that you have lab operator access, stop and contact the lab team.

**2. Drain the pool.**

```sh
lab drain blue
```

**3. Check for active work.**

```sh
lab status blue
```

Continue only when the status shows `active=0`. Otherwise, do not compact. You can return the pool to service with [the abort step](#abort-before-compaction).

> **STOP: check before compacting.** Confirm that the latest status for `blue` shows `active=0`. Compaction cannot be undone.

**4. Compact the pool.**

```sh
lab compact blue
```

Expect `free=40%`. If you do not see it, contact the lab team.

**5. Resume the pool.**

```sh
lab resume blue
```

**6. Confirm that the pool is ready.**

```sh
lab status blue
```

The procedure is complete when the status shows `ready`. If it shows `busy`, wait 3 minutes and check the status again. If it does not become `ready`, contact the lab team.

## Abort before compaction

Use this only if you have **not** started `lab compact blue`.

```sh
lab resume blue
lab status blue
```

Check that the status shows `ready`. If it shows `busy`, wait 3 minutes and check again. Aborting does not reduce disk usage, so tell the lab team if usage is still at or above 80%.

## If something goes wrong

| What you see | What to do |
|---|---|
| `active` is not `0` | Do not compact. Abort, or contact the lab team. |
| `free=40%` does not appear after compaction | Contact the lab team. There is no undo. |
| `busy` after resume | Wait 3 minutes, then run `lab status blue` again. |
| Any other unexpected result | Stop and contact the lab team. |
