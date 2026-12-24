# Job configuration reference

> **Owner:** the job's `owner` field. **Korea time:** `cron` is UTC, so add 9 hours for KST. **Skipped:** check for `pause: true`. **Timeouts are never retried;** only failures are.

**Source:** [`config/jobs.yaml` at `7c1e0aa`](https://github.com/example/shop/blob/7c1e0aa/config/jobs.yaml). This page is based on a supplied description of the file. The file and code were not inspected.

## Look up a job

Run these in a clone of `example/shop`. They have not been tested, and assume `name:` appears as written in the example below.

For the latest committed values on the default branch:

```sh
git fetch origin
git show origin/HEAD:config/jobs.yaml | grep -A6 'name: stock-alert'
```

For the snapshot this page describes:

```sh
git show 7c1e0aa:config/jobs.yaml | grep -A6 'name: stock-alert'
```

Replace `stock-alert` with your job. The output may include lines from the next job. There are 43 jobs and they change weekly, so they are not listed here.

## Fields

| Field | Meaning | Required | Default | Unit or allowed values |
|---|---|---|---|---|
| `name` | Job identifier | Unknown | Unknown | Text |
| `cron` | Schedule | Unknown | Unknown | Cron expression, UTC |
| `timeout_sec` | Time limit | No | `600` | Seconds |
| `retries` | Retry setting for failures, not timeouts | Unknown | Unknown | Number; limits unknown |
| `owner` | Who owns the job | Unknown | Unknown | Text, such as `inventory` |
| `pause` | `true` keeps the schedule but skips execution | Unknown | Unknown | `true` or `false` |

## Read an example

```yaml
- {name: stock-alert, cron: "*/10 * * * *", retries: 3, owner: inventory}
```

- **Owner:** `inventory`.
- **Schedule:** every 10 minutes, at :00, :10, :20 and so on, in both UTC and KST.
- **Time limit:** 600 seconds, because `timeout_sec` is omitted.
- **Retries:** set to 3 for failures. A timeout is not retried.
- **Pause:** not set here. The default is not documented.

## Convert to Korea time

KST is UTC+9 all year. A conversion can move the run to the next day. These schedules are illustrations, not jobs from the file.

| `cron` (UTC) | Runs in Korea (KST) |
|---|---|
| `0 0 * * *` | Daily at 09:00 |
| `0 18 * * *` | Daily at 03:00, the next day |
| `0 18 * * 1` | Tuesday at 03:00 (Monday 18:00 UTC) |

## Find why a run was skipped

1. Check whether the job had `pause: true` at the time of the run. Today's value may differ.
2. Review changes to the file:

   ```sh
   git log -p --date=iso -- config/jobs.yaml
   ```

   A commit time does not show when the change took effect. Check deployment records if you have them.
3. If the job was not paused, the cause is **unknown from this reference**. Check the run's logs and the scheduler code. Ask the listed `owner`.

## Behavior defined in code

The rule that failures retry but timeouts do not comes from code, not from the field list. Its file and line have not been identified. Raising `retries` will not rerun a timed-out job.
