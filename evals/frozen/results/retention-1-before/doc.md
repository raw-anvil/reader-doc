# Vault retention rule reference

Based on `vault@b17a932`, sources `rules.toml`

Look up rule fields, run times and reasons a file may remain. To see all rules, run:

```sh
vault rules list
```

## Fields

| Field | Meaning | Type | Required | Default | Allowed values |
|---|---|---|---|---|---|
| `bucket` | Bucket the rule applies to | String | Yes | None | String |
| `keep_days` | Retention period in days | Integer | No | `14` | `1` through `90` |
| `hold` | `true` suspends deletion without changing `keep_days` | Boolean | No | `false` | `true`, `false` |

## Example

These are example values. The snippet shows the fields, not the full layout of `rules.toml`.

```toml
bucket = "photos"
keep_days = 7
hold = true
```

The `photos` rule has a 7-day retention period, but the hold suspends deletion, even after those 7 days.

## Common questions

### Why does a file remain?

| Check | What it means |
|---|---|
| Is `hold` set to `true` for its bucket? | Deletion is suspended. |
| Is the file locked? | The code skips locked files. |
| Is it still within `keep_days`? | Its retention period has not ended. |
| Has a run occurred since it became eligible? | It may be waiting for the next daily run. |

Other causes are possible. This reference does not specify when the retention period starts or how to check whether a file is locked.

### When do rules run?

Rules run daily at **03:00 UTC**.

### What happens if `keep_days` is omitted?

It defaults to `14`.

### Does a hold change `keep_days`?

No. A rule with `keep_days = 7` and `hold = true` still has a `keep_days` value of `7`.

### Where can I see all rules?

Run `vault rules list`.
