# Runbook: Compact offline test pool `blue`

> **Status: Untested.** This procedure has not been run or verified.

## When to use

Use this runbook when disk usage on the offline test pool reaches 80%.

## Requirements

- Lab operator access

## Warning

**Compaction cannot be undone.** You can abort only before you run `lab compact blue`.

## Procedure

1. Run the access check and review the output.

   ```sh
   lab who
   ```

   Continue only if you have lab operator access.

2. Drain the pool.

   ```sh
   lab drain blue
   ```

3. Check the pool status.

   ```sh
   lab status blue
   ```

   **Continue only when the status shows `active=0`.** If it does not, do not compact. Check the status again, or [abort](#abort-before-compaction-only).

4. Compact the pool. This is the point of no return.

   ```sh
   lab compact blue
   ```

   Expected result: `free=40%`. If you see a different result, escalate to the lab team before you continue.

5. Resume the pool.

   ```sh
   lab resume blue
   ```

6. Confirm that the pool is ready.

   ```sh
   lab status blue
   ```

   The procedure is complete when the status shows `ready`. If it does not, escalate to the lab team.

## If a command reports busy

Wait 3 minutes, then retry the command. Before you retry `lab compact blue`, run `lab status blue` and confirm `active=0`.

A busy response from `lab compact blue` does not confirm that compaction never started. If you are unsure whether it started, do not abort. Escalate to the lab team.

## Abort (before compaction only)

If you have drained the pool but have **not** run `lab compact blue`:

```sh
lab resume blue
lab status blue
```

Confirm that the status shows `ready`. If it does not, escalate to the lab team.

Once compaction has started, there is no undo. Do not treat `lab resume blue` as a rollback.

## Escalation

Contact the lab team. Include:

- The last command you ran and its output
- The latest `lab status blue` output
- Whether `lab compact blue` was run
