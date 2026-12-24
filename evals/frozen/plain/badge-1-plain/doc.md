# Club Member Access Lookup

Use this page to identify a member, check whether their membership has expired, and find out why access was denied.

**Source:** `club@f719012`, `fields.yaml`

## Club fields

- **`member_id`**: text, required, unique. Identifies the member.
- **`tier`**: `bronze`, `silver`, or `gold`. Defaults to `bronze`.
- **`expires_on`**: date in UTC, optional. If missing, the membership does not expire.

### Example

- `member_id`: `R4`
- `tier`: `silver`
- `expires_on`: `2027-05-09`

R4's access stops at **2027-05-09 00:00:00 UTC**. The expiry date itself is not included.

## Identify a member

1. Get the member's `member_id`.
2. Find the record with that ID. Because `member_id` is unique, it should match only one member.
3. Confirm the ID on the record before reading `tier` or `expires_on`.

If no record matches, check the ID for typing errors. Do not use `tier` or `expires_on` to identify a member, since neither is unique.

## Determine expiry

1. Read `expires_on` on the member's record.
2. If it is missing, the membership has no expiry.
3. If it is present, compare the current **UTC** time with 00:00:00 on that date.

- **Before 00:00:00 UTC on `expires_on`:** not expired
- **At or after 00:00:00 UTC on `expires_on`:** expired, so access stops

For R4, 2027-05-08 23:59:59 UTC is before expiry. One second later, access stops.

> ⚠️ An unexpired membership does not guarantee access. Suspended members are always denied.

## Diagnose a denial

1. **Identify the member.** Find the record by `member_id`. If you cannot find it, resolve the ID before going further.
2. **Check suspension.** A suspended member is denied regardless of tier.
3. **Check expiry.** If the current UTC time has reached the start of `expires_on`, access has stopped.
4. **Escalate if neither applies.** If the member is not suspended and not expired, the rules on this page do not explain the denial. Pass on the `member_id` and the time of the denial in UTC.

A member can be both suspended and expired, so check both. Fixing one does not remove the other.

Changing `tier` does not lift a suspension or an expiry.
