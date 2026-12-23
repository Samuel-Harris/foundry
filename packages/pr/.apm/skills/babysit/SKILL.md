---
name: babysit
description: >-
  Keep a GitHub pull request merge-ready in a persistent loop by inspecting its
  current head, resolving unambiguous merge conflicts, addressing valid review
  comments, fixing PR-caused CI failures, pushing scoped fixes, and monitoring
  until required checks and review threads are clear. Use when the user asks
  the agent to babysit, watch, shepherd, or keep working on a PR until it is
  ready to merge.
---

# Babysit PR

Get the pull request to a merge-ready state and keep monitoring it until it is ready or a genuine
blocker needs the user. If you cannot tell which PR is meant, ask for its URL or number.

## Limits

- Unless the user explicitly asks, never discard their uncommitted work, force-push, rewrite
  published history, merge the PR, approve or dismiss reviews, or weaken branch protections.
- Push only from the PR's head branch, and never commit unrelated worktree changes.
- Never bypass a hook or a CI check: no `--no-verify`, no `git update-index --skip-worktree` or
  `--assume-unchanged`, and no bypass label unless the user explicitly asks. Fix the cause or report
  it as a blocker.
- Stay within the PR's scope. Report unrelated failures instead of fixing them, and do not change CI
  workflows to get a green result. Retry a transient failed job at most once.
- For a CI failure that looks unrelated, check whether the PR is behind the base branch and the
  base already holds a fix. Merge the base in when it does, before reporting a blocker.
- Update from the base branch by merging it, never by rebasing. When the two sides' intents
  conflict, abort the merge and ask.
- Ask the user about product or architectural questions a review comment raises.

## Review threads

Handle every active unresolved thread, including those from bots such as Bugbot. Check that a finding
is valid before acting on it. Never resolve a thread without a reply that cites the pushed fix commit's
SHA or gives the concrete reason no change is needed.

## PR description

After each push, fix every line of the description that the new diff made false. Edit only lines an
agent wrote; ask before rewriting a line a person may have written.

## Done

The PR is merge-ready when all of these hold for the current head SHA:

- GitHub reports no merge conflict, and no repository rule still blocks merging;
- every required check has succeeded, or ended neutral or skipped where that is allowed;
- no actionable review thread or requested change is outstanding; and
- the PR description is true of the head diff and omits no behaviour change.

A draft PR or a missing human approval is waiting state: keep monitoring if the user asked for
persistence.

Report the PR URL and head SHA, the changes pushed, and the check and review-thread status, keeping
checks run locally apart from checks seen on GitHub. For a blocker, give the smallest action the user
needs to take.
