# Job configuration reference

> Find a job's **owner**, its **run time in Korea** (cron is UTC, so add 9 hours) and **why it was skipped** (check `pause` first).
> Jobs change weekly, so look up current values in [the latest `config/jobs.yaml`](https://github.com/example/shop/blob/HEAD/config/jobs.yaml).

Based on `example/shop@7c1e0aa`, source [`config/jobs.yaml`](https://github.com/example/shop/blob/7c1e0aa/config/jobs.yaml). The details here come from a supplied description and have not been checked against the file or code.

Full current list, run inside a clone:

```sh
git fetch origin && git show origin/HEAD:config/jobs.yaml
```

## Common questions

### Who owns a job?

Search for its name and read `owner`:

```sh
git show origin/HEAD:config/jobs.yaml | grep -A6 'stock-alert'
```

In the example below, the owner is `inventory`. The output may include lines from the next job.

### When does it run in Korea?

Read `cron`, which is in UTC. Korea time (KST) is UTC+9 all year.

| `cron` (UTC) | Runs in Korea (KST) |
|---|---|
| `*/10 * * * *` | Every 10 minutes |
| `0 2 * * *` (illustration) | Daily at 11:00 |
| `30 15 * * 1-5` (illustration) | Tuesday to Saturday at 00:30 |

From 15:00 UTC onwards, the Korean date is the **next day**. Shift the weekday or day of month too.

### Why was it skipped?

1. Check `pause`. If it is `true`, the schedule stays but execution is skipped.
2. For a past run, check what `pause` was **at that time**. Change the example time to the missed run:

   ```sh
   git log -3 -p --until='2026-12-24 09:00 +0900' origin/HEAD -- config/jobs.yaml
   ```

   This shows recent changes by commit time, not deployment time. If the job's `pause` line is not shown, inspect the file at the newest commit listed with `git show <commit>:config/jobs.yaml`.
3. If `pause` was not `true`, this reference cannot give the cause. Check the run logs or ask the `owner`.

### Why was it not retried?

**Only failures are retried. Timeouts are never retried**, even when `retries` is above 0. This rule is in the code, not in `jobs.yaml`.

## Fields

| Field | Meaning | Required | Default | Unit or values |
|---|---|---|---|---|
| `name` | Job identifier | Not confirmed | Not confirmed | Text |
| `cron` | Schedule | Not confirmed | Not confirmed | Cron expression, UTC |
| `timeout_sec` | Time limit for a run | No | `600` | Seconds (600 = 10 minutes) |
| `retries` | Retry setting for failures, not timeouts | Not confirmed | Not confirmed | Number |
| `owner` | Who owns the job | Not confirmed | Not confirmed | Name, such as `inventory` |
| `pause` | Skip execution and keep the schedule | Not confirmed | Not confirmed | `true` skips execution |

## Example

```yaml
- {name: stock-alert, cron: "*/10 * * * *", retries: 3, owner: inventory}
```

`inventory` owns `stock-alert`, which is scheduled every 10 minutes with a 600-second timeout and `retries: 3` for failures. `pause` is not set here.

## Easy to confuse

- **Paused is not unscheduled.** A paused job still has its `cron` schedule.
- **A timeout does not use the retry setting.** Raising `retries` will not rerun a timed-out job.
