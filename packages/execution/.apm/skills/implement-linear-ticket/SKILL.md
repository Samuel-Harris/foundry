---
name: implement-linear-ticket
description: Take a Linear ticket to a merge-ready draft GitHub pull request. Resolve the issue, branch from origin/$BASE, plan, implement, run quick-review, open a draft PR, then babysit until merge-ready. Use when the user asks to implement a Linear ticket, take a ticket to a PR, or run the Linear-to-draft-PR workflow.
---

# Implement Linear Ticket

Take the Linear issue in `$ARGUMENTS` or the user's message (an ID or URL; ask if there is none) to a **draft** GitHub pull request that is ready to merge. `$BASE` is `main`.

This needs the Linear MCP server, which APM does not install. If it is unavailable, stop before doing anything else, say that it must be configured for the host, and link to its setup documentation.

## Limits

Do none of these unless the user explicitly asks:

- create a worktree;
- run a destructive git command (`git reset --hard`, `git checkout --`, branch deletion), amend, or force-push;
- update an existing PR or its description, mark the PR ready for review, enable auto-merge, or merge;
- fix a bug or follow-up outside the ticket's scope. File a Linear ticket for it instead, with what failed, where, the suspected cause and how to fix it.

Stage explicit paths only, never `git add .` or `git add -A`. Never commit secrets.

## Stop and ask

- The issue cannot be fetched or is not the intended one.
- The worktree is dirty before you create the branch.
- The ticket has no `gitBranchName`, or that branch already exists locally or on origin.
- The work needs a product, API, migration, rollout or compatibility decision that the ticket does not settle.
- Required checks cannot be run.
- `quick-review` finds a serious issue you cannot fix in scope. Do not commit.
- Rebasing onto `origin/$BASE` conflicts. Abort the rebase first.
- Going on would mean renaming the branch, changing the base, or doing something under Limits.
- The PR cannot become merge-ready without weakening checks, unrelated changes, or an external fix.

## Workflow

1. Read the ticket with its comments, relations, customer needs and linked documents. It is the source of truth for scope.
2. Create a branch named exactly as the ticket's `gitBranchName` from a freshly fetched `origin/$BASE`.
3. Post a short implementation plan in chat before editing: behaviour after the change, non-goals, design, blast radius, and the checks that will prove it.
4. Implement it with tests, and record the check commands and results for the PR.
5. Load the `quick-review` skill and pass it `$BASE`, the plan and the check results. Apply the correct, in-scope feedback, say in chat why you rejected any, and rerun the affected checks.
6. Commit with a message that names the issue key and why the change exists, rebase onto the latest `origin/$BASE`, and push. Open the PR with `gh pr create --draft --base "$BASE"`, titled `<issue-key>: <short title>`, with a `## Summary` section that includes the `quick-review` outcome and a `## Test plan` section that lists the recorded checks.
7. Load the `babysit` skill with the PR's number or URL. If the repository skips test jobs on draft PRs, do not wait for them or mark the PR ready to trigger them: run those suites locally and report the PR as merge-ready apart from CI, naming each skipped check and the local command that stood in for it.

Finish with the issue key, PR URL, final commit SHA, draft state, whether CI ran or was skipped, checks run, any review feedback not applied, and any remaining blocker.
