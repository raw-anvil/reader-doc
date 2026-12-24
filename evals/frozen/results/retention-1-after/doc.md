# Vault retention rules: why a file remains

A file can remain because its rule is on hold, the file is locked, or the daily run has not processed it yet. It may also still be within the `keep_days` retention period. Rules run **daily at 03:00 UTC**.

Source: `rules.toml` at `vault@b17a932`.

## See all rules

```sh
vault rules list
```

This command has not been run or verified for this document.

## Find why a file remains

| Check | What it means |
|---|---|
| The rule for the file's bucket has `hold = true` | Deletion is suspended. |
| The file is locked | The code skips it. This exception comes from the code, not from a rule field. |
| No 03:00 UTC run has occurred since the file became due | It is waiting for the next daily run. |
| The file is within `keep_days` | It is not yet due for deletion. |

## Fields

| Field | Type | Required | Default | Unit | Allowed values | Meaning |
|---|---|---|---|---|---|---|
| `bucket` | string | Yes | None | — | Further limits not specified | Bucket the rule applies to |
| `keep_days` | integer | No | `14` | days | `1` through `90` | Retention period |
| `hold` | boolean | No | `false` | — | `true`, `false` | `true` suspends deletion without changing `keep_days` |

## Example: photos on hold

These are the example's field values, not a complete TOML file layout:

```toml
bucket = "photos"
keep_days = 7
hold = true
```

The rule sets a 7-day retention period for `photos`, but deletion is suspended. A file older than 7 days therefore remains while the hold is on. `keep_days` stays `7`.

Setting `hold = false` removes this reason for keeping the file. A locked file is still skipped.

## Not specified

The supplied information does not say:

- which timestamp `keep_days` is counted from
- whether a file is due at exactly the retention limit or only after it
- how to check whether a file is locked
