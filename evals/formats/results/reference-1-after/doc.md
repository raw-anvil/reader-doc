# Job configuration reference

> **Owner:** read `owner`. **Korea time:** add 9 hours to `cron`, which is in UTC. **Skipped:** check `pause`; `true` keeps the schedule but skips execution.

**Source:** [`config/jobs.yaml` at `7c1e0aa`](https://github.com/example/shop/blob/7c1e0aa/config/jobs.yaml). This page is based on a supplied description. The file and code were not checked.

## Look up a job

The 43 jobs change weekly, so this page does not list them. From a clone of the repository (commands untested):

```sh
# Documented snapshot
git show 7c1e0aa:config/jobs.yaml

# Latest default branch, for current values
git fetch origin
git remote set-head origin --auto
git show origin/HEAD:config/jobs.yaml
```

Find the job by `name`. The deployed configuration may differ from the default branch; how changes are deployed is unknown.

## Fields

| Field | Required | Default | Unit or values | Meaning |
|---|---|---|---|---|
| `name` | Unknown | Unknown | Text | Job identifier, such as `stock-alert` |
| `cron` | Unknown | Unknown | Cron expression, **UTC** | Schedule |
| `timeout_sec` | No (has default) | `600` | Seconds | Time limit |
| `retries` | Unknown | Unknown | Count; range unknown | Retries after a failure, **not after a timeout** |
| `owner` | Unknown | Unknown | Text, such as `inventory` | Who owns the job |
| `pause` | Unknown | Unknown | `true` skips execution | Keeps the schedule |

## Read an example

```yaml
- {name: stock-alert, cron: "*/10 * * * *", retries: 3, owner: inventory}
```

- **Owner:** `inventory`.
- **Schedule:** every 10 minutes, in both UTC and Korea time.
- **Timeout:** 600 seconds, because `timeout_sec` is omitted.
- **Failure:** retries are set to 3.
- **Timeout reached:** no retry.
- **Pause:** omitted. Its default is not documented.

## Convert to Korea time

Korea Standard Time is UTC+9 all year. These schedules are invented examples:

| `cron` (UTC) | Runs in Korea |
|---|---|
| `0 1 * * *` | Daily at 10:00 |
| `0 18 * * *` | Daily at 03:00, on the next day |
| `0 18 * * 1` | **Tuesday** at 03:00, not Monday |

Check the date as well as the hour. From 15:00 UTC onward, the Korean date is one day later.

## Why was a job skipped?

1. Check `pause` in the configuration that was active at the scheduled time. If it was `true`, execution was skipped.
2. Convert `cron` to Korea time and confirm that a run was actually due.
3. If neither explains it, the cause is unknown from this reference. Check scheduler logs; their location is not documented.

A timeout is not a configured skip. It does not trigger a retry, even when `retries` is above zero.

## Behavior not visible in the YAML

**Only failures retry. Timeouts never do.** This rule is implemented in code, but the file and line have not been identified.

Also unconfirmed:

- Whether `retries: 3` means up to four attempts in total
- Whether a new run can start while the previous one is still running or retrying
