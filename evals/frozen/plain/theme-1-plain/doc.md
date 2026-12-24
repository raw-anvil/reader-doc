---
title: Demo Theme Release (mint)
type: runbook
tested: "Feb 2"
---

# Demo Theme Release: `mint`

> [!info] Before you start
> - **Access:** Designer access is required.
> - **Last tested:** Feb 2
> - **Time limits:** verify within **90 seconds** of publishing. Undo within **15 minutes**.

> [!warning] If locked
> Wait **2 minutes**, then retry the command that was locked.

## 1. Save the current theme ID

```sh
theme current
```

- [ ] Record the ID before doing anything else.

**OLD_ID:** `__________`

> [!danger] Do not continue without OLD_ID
> You need it to undo the release.

## 2. Preview `mint`

```sh
theme preview mint
```

- [ ] The logo is present in the preview.

> [!danger] Stop if the logo is missing
> **Do not publish.** Ask Design.

## 3. Publish

Continue only if OLD_ID is saved and the logo check passed.

```sh
theme publish mint
```

**Published at:** `__________`

## 4. Verify the release

Within **90 seconds** of publishing, run:

```sh
theme current
```

- [ ] The output shows `mint`.

If `mint` does not show within 90 seconds, treat the release as failed and go to [[#Undo]].

## Undo

Undo within **15 minutes**. Replace `OLD_ID` with the ID saved in step 1.

```sh
theme restore OLD_ID
```

Then verify:

```sh
theme current
```

- [ ] The output shows the old ID.
