# Vault retention rules: configuration reference

Source: `rules.toml` in `vault@b17a932`

## Fields

| Field | Type | Required | Default | Allowed values | Description |
|---|---|---|---|---|---|
| `bucket` | string | Yes | None | | The bucket the rule applies to. |
| `keep_days` | integer | No | `14` | `1` through `90` | The number of days to keep files. |
| `hold` | boolean | No | `false` | `true`, `false` | `true` suspends deletion without changing `keep_days`. |

## Example

These values keep the retention period for `photos` at 7 days, with deletion currently suspended:

```toml
bucket = "photos"
keep_days = 7
hold = true
```

To resume deletion, set `hold = false`. `keep_days` stays at `7`.

## Schedule

Rules run daily at **03:00 UTC**. A file that becomes eligible for deletion after a run is not deleted by the rules until a later run.

## Why is my file still there?

Check for these causes:

- **The rule is on hold.** `hold = true` suspends deletion, however old the file is.
- **The retention period has not passed.** Check the rule's `keep_days`. If it is omitted, it is `14`.
- **The rules have not run yet.** The next run is at the next 03:00 UTC.
- **The file is locked.** The code skips locked files.

## See all rules

```sh
vault rules list
```
