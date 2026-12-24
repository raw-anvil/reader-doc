---
title: Release the mint demo theme
type: runbook
tags:
  - runbook
  - demo-theme
last_tested: "Feb 2 (year not recorded)"
---

# Release the mint demo theme

> [!summary] Preview, check the logo, then publish
> - **Use when:** you are releasing the `mint` demo theme.
> - **You need:** Designer access.
> - **Stop if:** the logo is missing in the preview. Ask Design and do not publish.
> - **Done when:** `theme current` shows `mint` within 90 seconds of publishing.
> - **Undo:** within 15 minutes, run `theme restore OLD_ID`.
> - **Last tested:** Feb 2.

## Before you start

Confirm that you have Designer access.

## Release

### 1. Save the current theme ID

```sh
theme current
```

Write down the ID shown. This is `OLD_ID`, which you need to undo the release.

**Old theme ID:** `__________`

Do not continue until you have saved it.

### 2. Preview mint

```sh
theme preview mint
```

Check the logo in the preview.

> [!warning] Missing logo: stop here
> Do not run the publish command. Ask Design.

### 3. Publish mint

Continue only if the logo check passed.

```sh
theme publish mint
```

Note the publish time: `__________`

### 4. Verify the release

Run this to confirm that `mint` is current within 90 seconds of publishing:

```sh
theme current
```

- **Shows `mint`:** the release is done.
- **Does not show `mint` yet:** check again until the 90 seconds have passed.
- **Still not `mint` after 90 seconds:** the release is not verified. Decide whether to undo while the 15-minute window is open.

## Undo the release

Use this within 15 minutes of publishing. Replace `OLD_ID` with the ID saved in step 1.

```sh
theme restore OLD_ID
```

Then verify:

```sh
theme current
```

The undo is complete when the output shows the old ID.

## If something goes wrong

| Problem | Action |
|---|---|
| Logo is missing | Stop before publishing and ask Design. |
| Theme is locked | Wait 2 minutes, then retry the command. The undo window still applies. |
| `mint` is not current after 90 seconds | Do not mark the release done. Consider undoing it. |
| Old ID is not shown after restore | Do not mark the undo done. |

> [!note] Not covered by this runbook
> No steps are defined for a lock that persists, a failed restore or an undo needed after 15 minutes.
