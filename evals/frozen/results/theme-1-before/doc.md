---
type: runbook
date: 2026-12-24
sources:
  - Release notes supplied by the requester
last_tested: "Feb 2 (year not recorded)"
---

# Release the mint demo theme

> [!summary]
> **When to use:** you are releasing the `mint` demo theme.
> **Done when:** `theme current` shows `mint` within 90 seconds of publishing.
> **Undo:** restore the saved old ID within 15 minutes.
> **Stop if:** the logo is missing in the preview. Ask Design.

## Before you start

- You need **Designer access**.
- Have a place to record the old theme ID. You need it to undo the release.

## 1. Save the current theme ID

```sh
theme current
```

**Success:** you can identify the current theme ID.

**Save it now as `OLD_ID`:** `________________`

Do not continue without a saved ID.

## 2. Preview mint and check the logo

```sh
theme preview mint
```

**Success:** the logo appears in the `mint` preview.

> [!warning] Stop before publishing
> If the logo is missing, **do not publish**. Ask Design. Continue only when the preview shows the logo.

## 3. Publish mint

Confirm that `OLD_ID` is saved and the logo is visible. Then run:

```sh
theme publish mint
```

Note the publish time: `________________`

## 4. Verify the release

```sh
theme current
```

**Success:** the result shows `mint` within 90 seconds of publishing.

If it does not, do not treat the release as complete. The 15-minute undo window still applies.

## Undo the release

Run this within 15 minutes. Replace `OLD_ID` with the value saved in step 1.

```sh
theme restore OLD_ID
```

Then verify:

```sh
theme current
```

**Success:** the result shows the saved old ID.

## Problems

| What you see | What to do |
|---|---|
| Logo missing in preview | Stop. Ask Design. |
| Theme is locked | Wait 2 minutes, then retry the blocked command. If undoing, the 15-minute window still applies. |
| `mint` not shown after 90 seconds | Treat the release as unverified. To back out, use [[#Undo the release]]. |

## Not covered

- Escalation owner and Design contact: unassigned.
- What to do if the lock remains after waiting.
- What to do after the 15-minute undo window has passed.
- Exact command output and lock error text.

**Last tested:** Feb 2. The year and test scope are not recorded.
