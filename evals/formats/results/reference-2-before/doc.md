# Scheduled jobs reference: owner, run time and skips

> Find a job's `owner` and `cron` in `config/jobs.yaml`. Add 9 hours to UTC for Korea time (KST). If a run was skipped, check whether `pause` was `true` at that time.

Based on example/shop@7c1e0aa (commit date not checked), source [config/jobs.yaml](https://github.com/example/shop/blob/7c1e0aa/config/jobs.yaml). This page was written from a description of the file. The file and scheduler code were not checked.

Jobs change weekly, so look up current values in the repository. In a clone, this prints the full list from the default branch:

```sh
git fetch origin && git show origin/HEAD:config/jobs.yaml
```

## Common questions

To find one job, replace `stock-alert` with its name. This assumes each job is written on one line, as in the example below.

```sh
git show origin/HEAD:config/jobs.yaml | grep -F 'name: stock-alert,'
```

| Question | How to answer | Example answer |
|---|---|---|
| Who owns it? | Read `owner` | `stock-alert` is owned by `inventory` |
| When does it run in Korea? | Read `cron` as UTC, then add 9 hours | `*/10 * * * *` runs every 10 minutes in KST too |
| What if it runs once a day? | Convert the hour and check for a date change | `0 18 * * *` (made-up value) is 03:00 KST the next day |
| Why was it skipped? | Check `pause` as of the missed run | `pause: true` means execution was skipped |
| Why was there no retry? | Check whether the run failed or timed out | Timeouts are never retried |

When the KST conversion crosses midnight, any day-of-week or day-of-month in `cron` shifts to the next day too.

## Fields

| Field | Meaning | Required | Default | Unit or allowed values |
|---|---|---|---|---|
| `name` | Job name | Not verified | Not verified | Text |
| `cron` | Schedule | Not verified | Not verified | Cron expression, UTC |
| `timeout_sec` | Time limit for a run | No (has a default) | `600` | Seconds |
| `retries` | Retry setting for failed runs | Not verified | Not verified | Number (exact counting not verified) |
| `owner` | Who owns the job | Not verified | Not verified | Text, such as `inventory` |
| `pause` | `true` keeps the schedule but skips execution | Not verified | Not verified | `true` (other values not verified) |

## Example

```yaml
- {name: stock-alert, cron: "*/10 * * * *", retries: 3, owner: inventory}
```

`inventory` owns `stock-alert`, which is scheduled every 10 minutes with a 600-second default timeout, a retry setting of 3 and no `pause` entry.

## Easy to confuse

- **Failure and timeout:** only failures retry. A timeout does not, even when `retries` is above 0. This rule is in the code, not in `jobs.yaml`.
- **Paused and removed:** a paused job keeps its schedule, so having a schedule does not show that it executes.
- **Current and past values:** today's `pause` value may not explain last week's skip. View the file's history:

  ```sh
  git log -p --date=iso origin/HEAD -- config/jobs.yaml
  ```

  A commit date is not a deployment date. Confirm which version the scheduler was using.
- **Skipped without a pause:** this page does not cover other causes. Check the scheduler's logs and ask the job's `owner`.
