# Job configuration reference

> **Owner:** read `owner`. **Korea time:** add 9 hours to the UTC `cron` time. **Skipped:** check `pause`; `true` skips execution but keeps the schedule.

**Source:** [`config/jobs.yaml` at `7c1e0aa`](https://github.com/example/shop/blob/7c1e0aa/config/jobs.yaml) in [example/shop](https://github.com/example/shop). This page is based on a supplied description; the file and code were not inspected.

## Look up a job

Run inside a clone of the repository. These commands are untested.

```sh
# Pinned version used by this page
git show 7c1e0aa:config/jobs.yaml

# Current jobs on the remote default branch
git fetch origin
git show origin/HEAD:config/jobs.yaml
```

Find the entry by `name`. The job list (43 jobs) changes weekly, so it is not copied here. Use the current version for present-day questions. For a past run, use the revision deployed at that time.

## Fields

| Field | Meaning | Default / unit |
|---|---|---|
| `name` | Job identifier | Not stated |
| `cron` | Schedule in UTC | Not stated |
| `timeout_sec` | Time limit for the job | `600` seconds |
| `retries` | Retry setting; applies to failures, **not timeouts** | Count; default not stated |
| `owner` | Owner of the job | Not stated |
| `pause` | `true` keeps the schedule but skips execution | Boolean; default not stated |

Which fields are required is not stated.

## Example

```yaml
- {name: stock-alert, cron: "*/10 * * * *", retries: 3, owner: inventory}
```

- **Owner:** `inventory`
- **Runs:** every 10 minutes, in both UTC and Korea time
- **Time limit:** 600 seconds, because `timeout_sec` is omitted
- **Retries:** set to `3` for failures; a timeout is not retried
- **Pause:** omitted; check the code for the default

## Convert to Korea time

Korea Standard Time (KST) is UTC+9. These are invented schedules in five-field cron:

| UTC `cron` | Runs in Korea |
|---|---|
| `0 1 * * *` | Daily at 10:00 |
| `0 18 * * *` | Daily at 03:00, the next calendar day |
| `0 18 * * 1` | Tuesdays at 03:00 (Monday in UTC) |

A UTC time of 15:00 or later falls on the next day in Korea. Check weekday and day-of-month fields when this happens.

## Why was a job skipped?

1. Check `pause` in the revision deployed at the scheduled time.
2. If it is `true`, that explains the skipped execution.
3. Otherwise, the configuration description gives no other skip reason. Check the scheduler's run logs and code.

A job that ran and timed out was not skipped. It is not retried, even if `retries` is above zero.

**Code-only behavior:** “failures retry, timeouts do not” is not visible in the YAML fields. The implementing file and line have not been identified.
