# Club member fields and access lookup

> Find a member by `member_id`. Access stops at **00:00 UTC at the start of `expires_on`**. A suspended member is denied regardless of tier.

Based on club@f719012 (commit date not supplied), source `fields.yaml`.

To view the full source from a `club` checkout (command not tested; assumes the file is at the repository root):

```sh
git show f719012:fields.yaml
```

## Club fields

| Field | Meaning | Required | Default | Type or allowed values |
|---|---|---|---|---|
| `member_id` | Identifies the member; unique | Yes | None stated | Text |
| `tier` | Member's tier | Not stated | `bronze` | `bronze`, `silver`, `gold` |
| `expires_on` | Date on which access stops | No | Missing means no expiry | Date, UTC |

## How do I identify a member?

Match the member's ID against `member_id`, for example `R4`. Do not identify a member by `tier` or `expires_on`; only `member_id` is specified as unique.

## When does access expire?

1. Read the member's `expires_on`.
2. If it is missing, the member has no expiry. Suspension still denies access.
3. If it has a date, access stops when that date begins in UTC.

For `expires_on=2027-05-09`:

| Time (UTC) | Result of the expiry rule |
|---|---|
| 2027-05-08 23:59:59 | Not yet expired |
| 2027-05-09 00:00:00 | Expired; access stops |

In Korea (UTC+9), this cutoff is 2027-05-09 09:00.

## Why was a member denied?

1. **Confirm the record.** Match the `member_id`.
2. **Check suspension.** If the member is suspended, that is sufficient to deny access. Changing the tier does not override it.
3. **Check expiry.** Compare the time of the denied attempt, in UTC, with the start of `expires_on`. At or after that moment, the membership is expired.
4. **If neither applies,** the cause is not explained by these rules. Escalate with the `member_id` and the UTC time of the attempt.

Check both suspension and expiry, because both can apply to the same member.

## Example record

```text
member_id=R4, tier=silver, expires_on=2027-05-09
```

This is a silver-tier member whose access stops at 2027-05-09 00:00 UTC, or earlier if suspension applies. The example does not say whether R4 is suspended.

## Not covered by the supplied rules

- Where member records are viewed, and where suspension status is stored. Suspension is not one of the three fields above.
- Whether tier affects which access a member receives.
- Whether `member_id` matching is case-sensitive.
- How unknown IDs, invalid tiers or malformed dates are handled.
- Who receives an escalation.
