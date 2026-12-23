---
description: Core engineering rules for agent-written code — project rules, simplicity, scope, comments, tests, dependencies, reporting, and pull request scope and size.
applyTo: "**/*"
---

# Software engineering rules

## Project rules

Before editing, read every `AGENTS.md` from the repository root down to the directory you edit, and follow them. Claude Code does not load `AGENTS.md` by itself.

## Before you start

- State your assumptions. When a request could mean several things, say which you picked so the user can correct it. If something is confusing, say what and ask.
- Name the trade-off in each implementation choice. Where two or three approaches exist, present them briefly with a recommendation.
- Each concurrent actor, guard, cap or recovery path needs a requirement or a measurement behind it. Without one, ship the simpler design and say what would make you add the part later.
- Set a success criterion you can check before writing code. If you cannot make it specific, ask.
- For anything that takes more than one step, state the plan before executing.

## Code

- Add only what a current caller or requirement needs: no speculative abstraction, configuration, error handling, thin wrappers or parameters that only tests pass.
- Reuse the repository's existing helper, constant or type. If you write a second one, say in the PR why the first does not fit.
- Fail loudly. Do not catch an error to return a default, log and carry on, or report success unless a requirement says the work should succeed without that step. In a batch, fail and report the bad item, and carry on with the rest.
- No nested ternaries.
- Comments and docstrings explain why, never what. They do not mention the PR, stack, phase, review, history or future plans. Prefer a well-named function or constant to a comment.
- Do not push a file past 1,000 lines, tests included, or grow one already past it. Split it along an existing seam into a new folder named after the unit. Exceptions are generated output, lockfiles, data fixtures, or one cohesive unit; state the reason in the PR. Do not split a file that is already over unasked.

## Scope

- Do what was asked. List other work worth doing at the end and leave it alone, including existing dead code and formatting.
- When the code you are changing would be clearer behind a different structure (a repeated shape, a branch that keeps growing, a concept split across files), say so at the end with the refactor you would make and what it would cost. Make it only when asked, in its own PR.
- If a fix cascades well beyond the request, stop and get the user's agreement before continuing.
- A refactor keeps every guard, default and side effect. Say in the PR what behaviour it drops or changes.
- Rebase onto the base branch; do not merge other PR branches into yours.

## Tests

- Start a bug fix with a test that fails because of the bug.
- Prove each new test can fail. Before committing it, break the line it guards (revert the fix, invert the condition or remove the guard), watch the test fail, then restore the line. Delete a test that passes either way.
- One test per behaviour, at the lowest layer that owns it, in the module that already tests that unit.
- Assert outputs or side effects. Do not write tests that check a file exists or contains fixed text, repeat a constant, only assert which mocks were called, test the library, or assert the contents of data that is meant to change.
- Do not test CI workflow files. Test the script the workflow calls, and use real CI runs as evidence for the rest. The exception is a test that pins the permissions granted to a CI or service identity.
- Skip a test that needs a particular operating system or environment elsewhere, with a stated reason.
- If you change or remove an existing test, or cannot test something, say so in the PR.
- Exercise the changed path itself before calling it done: the local stack for UI or full-stack changes, the script or job for tooling. Say what you ran.

## Dependencies

- Say why you are adding a dependency.
- Bump packages released together, such as `@vitest/*`, to matching versions. Upgrade a dependency rather than patching it in place.
- Regenerate lockfiles with the package manager, never by hand.

## Reporting

- Label any claim you have not checked in this session as unverified.
- Flag concerns. When you built what was asked but think the approach has a problem, say what it is and what you would do instead.
- When a review comment names a pattern, fix it across every PR in the stack in the same round. Cite the commit when you reply "done".
- End every summary that follows a PR change with the PR link. Do not use labels you invented during the session. Describe what the user does and now sees.

## Before you hand off: diff against siblings

For every route, query, handler, component, config block, registry entry, dispatch case and call site your diff adds or changes:

1. Name its closest sibling: the code that does the same job for another case.
2. List each guard, option and step the sibling applies (permission and entitlement checks, feature flags, validation and normalisation, null and zero handling, cleanup, timeouts, cache and refetch options, error mapping, registry and catalogue entries) and carry each one over, or say in the PR why not.
3. Search (`rg` the function, field, enum value or literal) for every other path that does the same job as one you changed, and change it too or name it as out of scope in the PR. When you fix a reported bug, apply this to the paths that share its cause.

## Pull request scope and size

- One PR makes one atomic change. Refactors, renames, dependency bumps and clean-up the change does not need go in their own PRs. A refactor it depends on goes in its own PR below it in a stack.
- **A PR must not exceed 2,500 hand-written changed lines**: additions plus deletions against its own base branch, including tests, migrations and formatting. Generated files do not count. A file is generated only when rerunning a tool on inputs in the repository reproduces it exactly and nobody edits it by hand. When generated files take the raw total over 2,500, state the hand-written count in the PR description.
- Split independent changes into separate PRs against the base branch. Split dependent or oversized changes into a real GitHub PR stack, where each PR targets the branch below it.
- Every PR in a stack must be mergeable in order and leave the base branch working, tested and safe to deploy, even if the later PRs never merge.
- Never put code in one layer that a later layer deletes or rewrites. Add groundwork for a later PR only when you can name that PR and the call site.
- If the work cannot be split safely, ask the user. Do not silently exceed the limit.
