# Job configuration reference

Find the job by `name` in [`config/jobs.yaml`](https://github.com/example/shop/blob/7c1e0aa/config/jobs.yaml), then check:

| Question | Answer |
|---|---|
| Who owns it? | Read `owner`. |
| When does it run in Korea? | Read `cron`, which is in UTC, and add 9 hours for Korea Standard Time (KST). |
| Why was it skipped? | Check for `pause: true`. It keeps the schedule but skips execution. |
| Why was there no retry? | Check whether the run timed out. Timeouts are never retried; only failures are. |

## Look up the current job

The 43 jobs change weekly, so this page does not list them. The count and field descriptions here come from the information supplied for this page. The file and code were not checked.

Run these in a clone of `example/shop`. The commands are untested.

```sh
# Latest version on the remote's default branch
git fetch origin
git show origin/HEAD:config/jobs.yaml

# Version this page is pinned to
git show 7c1e0aa:config/jobs.yaml
```

For an incident, use the configuration that was deployed when the run was due. It may differ from both versions above.

## Fields

| Field | Meaning | Unit or values | Default |
|---|---|---|---|
| `name` | Job identifier | Example: `stock-alert` | Not specified |
| `cron` | Run schedule | Cron expression, **UTC** | Not specified |
| `timeout_sec` | Time limit for the job | Seconds | `600` (10 minutes) |
| `retries` | Retry setting for failures, not timeouts | Example: `3` | Not specified |
| `owner` | Owner of the job | Example: `inventory` | Not specified |
| `pause` | Skips execution while keeping the schedule | `true` skips | Not specified |

Which fields are required is not specified.

## Example

```yaml
- {name: stock-alert, cron: "*/10 * * * *", retries: 3, owner: inventory}
```

- **Owner:** `inventory`
- **Schedule:** every 10 minutes (`:00`, `:10`, `:20` and so on), in both UTC and KST
- **Timeout:** 600 seconds, because `timeout_sec` is omitted
- **Retries:** set to 3 for failures; a timeout is not retried
- **Pause:** `pause` is not set in this example

## Convert UTC to Korea time

KST is UTC+9. These schedules are illustrations, not jobs from the file.

| `cron` (UTC) | Runs in KST |
|---|---|
| `0 0 * * *` | Every day at 09:00 |
| `30 15 * * *` | Every day at 00:30 (the next day relative to UTC) |
| `0 20 * * 1` | Tuesday at 05:00 (Monday 20:00 UTC) |

When the UTC time is 15:00 or later, the KST date is one day ahead. Check day-of-week and day-of-month fields carefully.

## If a run is missing

1. Check `pause` in the configuration that applied at that time.
2. Convert the scheduled time to KST and confirm the run was actually due.
3. If neither explains it, ask the team in `owner`. This page does not cover other causes of skipped runs.

## Behavior defined in code

The rule that only failures retry, never timeouts, is not part of the field list above. It is defined in the code. The file and line that implement it have not been identified.
