---
name: quick-review
description: "Launch both thermo-nuclear review subagents in parallel, then synthesise their findings. Use for a quick review, thermos, double thermo review, or combined bug/security and code-quality branch audits."
---

# Quick review

This skill owns the review packet, the launch of both reviewers and the synthesis. Callers pass `$BASE` and, optionally, a ready-made packet, the implementation plan and verification evidence.

## Packet

Use the caller's packet if there is one. Otherwise gather every edit from the merge-base with `$BASE` to the working tree, with the contents of untracked files:

```bash
git fetch origin "$BASE"
MERGE_BASE=$(git merge-base "origin/$BASE" HEAD)
git diff -M "$MERGE_BASE"
git ls-files --others --exclude-standard
```

`$BASE` is a branch name without `origin/`. Without one from the caller, take it from the user's request or the PR's base, never from `@{upstream}` or an assumed `main`. If it is still unknown, ask.

## Review

Dispatch `thermo-nuclear-review-subagent` and `thermo-nuclear-code-quality-review-subagent` in parallel. Give both the same packet, plan and evidence, and ask for prioritised findings with file references.

Then report one verdict and one deduplicated list of findings, with any remaining uncertainty. Judge each finding yourself, and do not repeat the reviewers' reports.

## When a pass can be skipped

A commit that changes only prose, or only a few lines of tests, needs no pass of its own when a later review reads the whole diff. Say in the hand-off that you skipped it and which review covers it. Always run a pass on a code change, including a merge-conflict resolution that changed code.
