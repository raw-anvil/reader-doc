# Club member access lookup

> Find the member by `member_id`. **Deny access if the member is suspended**, whatever the tier. Also deny it from **00:00 UTC on `expires_on`**. No `expires_on` means no expiry.

**Source:** `fields.yaml` in `club@f719012`. This page is based on a supplied summary of the source, not a direct read of the file.

**Extraction command (not run):** run this in the `club` repository. The file's path within the repository is assumed to be its root.

```sh
git show f719012:fields.yaml
```

## Club fields

| Field | Required | Type | Default or if missing | Allowed values or rule |
|---|---|---|---|---|
| `member_id` | Yes | Text | No default stated | Unique |
| `tier` | Not stated | Not stated | `bronze` | `bronze`, `silver`, `gold` |
| `expires_on` | No | Date (UTC) | No expiry | Access stops at the start of this date |

## Identify the member by `member_id`

Match on the member's `member_id`, which is unique. Do not use `tier` or `expires_on` to identify someone.

## Determine expiry in UTC

| `expires_on` | Current time | Result |
|---|---|---|
| Missing | Any | Not expired |
| Set | Before 00:00 UTC on that date | Not expired |
| Set | At or after 00:00 UTC on that date | Expired, so deny |

"Not expired" does not override a suspension.

## Example: R4 loses access when 2027-05-09 begins

```text
member_id=R4
tier=silver
expires_on=2027-05-09
```

| Time (UTC) | Expiry result |
|---|---|
| 2027-05-08 23:59:59 | Not expired |
| 2027-05-09 00:00:00 | Expired, so deny |

In Korea Standard Time (UTC+9), the cutoff is 2027-05-09 09:00.

The example does not say whether R4 is suspended. If R4 is suspended, deny access even before the cutoff.

## Diagnose a denial

1. **Confirm the record.** Check that its `member_id` matches the person's ID.
2. **Check suspension.** A suspended member is denied. Changing the tier does not lift this.
3. **Check expiry.** If `expires_on` is set, compare the time of the denied attempt, in UTC, with 00:00 UTC on that date.
4. **If neither applies, record the cause as unknown.** Note the `member_id`, attempt time, `tier`, `expires_on` and suspension status for follow-up.

A member can be both suspended and expired. Check both before concluding that fixing one will restore access.

## Not covered by the supplied information

- Where member records are viewed
- Which field or system records suspension
- Whether any tier limits access to particular areas or services
- What happens if no record matches, or a value is invalid
- Who handles unexplained denials
