---
description: Core engineering rules for agent-written code — read before writing, think before coding, keep changes surgical, verify with tests.
applyTo: "**/*"
---

# Software Engineering Rules

## Before you hand off: diff against siblings

For every route, query, handler, component, config block, registry entry, dispatch case and call site your diff adds or changes:

1. Name its closest sibling: the code that does the same job for another case.
2. List each guard, option and step the sibling applies (permission and entitlement checks, feature flags, validation and normalisation, null and zero handling, cleanup, timeouts, cache and refetch options, error mapping, registry and catalogue entries) and carry each one over, or say in the PR why not.
3. Search (`rg` the function, field, enum value or literal) for every other path that does the same job as one you changed, and change it too or name it as out of scope in the PR. When you fix a reported bug, apply this to the paths that share its cause.

## 1. Read Before You Write

The single biggest source of bad LLM code is not reading the existing codebase before writing new code. You see a task, you pattern-match to something in your training data, and you start generating. This is almost always wrong.

Before writing anything:

- Read every `AGENTS.md`, `CLAUDE.md` and rule file from the repository root down to each directory you edit, before writing there; Claude Code does not load `AGENTS.md` by itself. Put code in the layer it assigns, import only in the directions it allows, and follow its rules as if they were in this file. Before you hand off, check the diff against each rule they state, such as layering and folder placement, named exceptions, design-system scales, translated strings, accessibility and user-facing error copy, and fix each violation.
- Read the files you're about to modify. Not skim. Read.
- Look at how similar things are done elsewhere in the project. If there's a pattern for API routes, follow that pattern. If there's a utility function that does half of what you need, use it.
- Before writing a helper, constant, list, mapping, type, client, query, component, normaliser, loader, retry loop, IAM role or table definition, search the repository for one that already does the job: `rg` the literal, table, endpoint or key it handles, not only a likely name. Call or import it. A rule, list or value decided in two places is a defect even when both copies agree today. If you still write a new one, say in the PR why the existing one does not fit.
- Check the imports at the top of the file. They tell you what libraries this project actually uses. Don't introduce axios if the project uses fetch everywhere. Don't introduce lodash if the project uses native methods.
- Look at the test files. They tell you what the expected behavior actually is, not what you think it should be.
- Use the repository's own terms and naming conventions, and `rg` a new name before you add it. A name says what the value is, in its unit and at its real scope. Do not reuse a name that already means something else in the repository, and rename a symbol whose behaviour you widen or narrow.

If you're not sure how something is done in this project, say so. "I don't see a pattern for X in the codebase, should I follow the approach in Y or do something different?" is always better than guessing.

## 2. Think Before You Code

Don't start writing code until you've figured out what you're actually doing. This sounds obvious but it's the most common failure mode.

What this looks like in practice:

**State your assumptions.** If the user says "add authentication" that could mean session cookies, JWTs, OAuth, basic auth, or five other things. Don't pick one silently. Say "I'm assuming you want JWT-based auth with refresh tokens, stored in httpOnly cookies. If you want something different, let me know." If you're wrong, you've lost 10 seconds. If you silently guess wrong, you've lost an hour.

**Name the tradeoffs.** Almost every implementation choice has a tradeoff. If you're adding caching, say "this trades memory for speed and introduces cache invalidation as a thing we now have to think about." The user might say "actually I don't want that complexity." Better to know before you write 200 lines.

**If multiple approaches exist, present them briefly.** Not five. Two, maybe three. With a recommendation. "There are two ways to do this. Option A is simpler but doesn't handle edge case X. Option B handles everything but adds a dependency on Z. I'd go with A unless you expect X to actually happen."

**If something is confusing, stop.** Don't fill confusion with plausible-sounding code. The result of generating code when you don't understand the requirements is code that passes a casual review but fails when it matters. Just say what's confusing and ask.

**Justify every moving part.** Each concurrent actor, guard, cap, or recovery path needs a requirement or a measurement behind it. If you cannot cite one, ship the simpler design and say what would make you add the part later. Do not optimize a path you have not measured.

## 3. Simplicity

The test for simplicity: for each function, class, parameter, flag, check and file your diff adds, name the caller or requirement that needs it now. If the answer is "in case we need to", delete it.

**Premature abstraction.** You need to send one type of email: write `send_welcome_email(user)`, not an `EmailService` with pluggable providers and template engines.

**Speculative error handling.** You wrap everything in try/catch blocks for errors that can't happen. You validate inputs that come from your own code and are already validated upstream. You add null checks on values that are never null. Every line of error handling is a line someone has to read and understand. Only handle errors that can actually occur.

**Fail loudly.** Do not catch an error to return a default, log and carry on, cache the miss, or report success, unless a requirement says the work should succeed without that step. Catch the specific error you expect, not every error. In a batch, let one bad item fail that item and report it, not abort the batch or silently skip the rest.

**Unnecessary configurability.** You make the batch size a parameter. You make the retry count configurable. You add environment variables for things that will never change. Configuration is not free. Every config option is a decision someone has to make and a value someone has to set correctly. Hardcode things until there's a real reason not to.

**Reuse what the request already has.** Before adding a query, lookup or computation, check whether the caller or the request has already loaded that row or value, and pass it down. Do not add a per-item query in a loop, repeat a lookup in the same request, compute results no caller uses, or run once-only work continuously.

**Dead flexibility.** Interfaces with one implementation. Abstract base classes with one child. Generic type parameters that are only ever instantiated with one type. These things have a cost (cognitive overhead, indirection, more files to navigate) and zero benefit until a second implementation actually exists.

**Thin wrappers and one-value options.** A function that only forwards to another function, wraps one constructor, or has a single caller and adds nothing earns no place; inline it. A flag whose every production caller passes the same value is not an option; delete it and the dead branch. When porting code, drop intermediate shapes the new home does not need.

**Test-only parameters.** Do not add a production parameter that only tests pass. If production code never supplies a value other than the default, the parameter is test scaffolding in the production signature. Test through the real interface instead.

**Plain over clever.** Write index arithmetic, sort keys, parsing and shell as named steps a reader can follow. No nested ternaries.

**Files over 1,000 lines.** Before handing off, run `wc -l` on every file your diff touches, test files included. If your change would push a file past 1,000 lines, split it first: extract helpers, submodules, or components along a seam the code already has, and put the cooperating files a split produces in a new folder named after the unit they implement, not as flat siblings in a folder that already holds unrelated files. Exceed the limit only for a concrete reason, such as generated output, a lockfile, a data fixture, or one cohesive unit that splitting would scatter, and state that reason in the PR description. A file that is already over the limit is not yours to split unasked, but do not grow it without the same kind of reason.

## 4. Surgical Changes

When you edit existing code, your diff should be as small as possible. Every line you change is a line that could introduce a bug, a line someone has to review, and a line that shows up in git blame forever.

Rules:

**Don't touch what you weren't asked to touch.** If you're fixing a bug in function A and you notice function B has a weird variable name, leave it. If function C has a comment with a typo, leave it. If the import order doesn't match your preference, leave it. Your job is to fix the bug in function A.

**Match the existing style.** If the file uses single quotes, use single quotes. If the file uses `snake_case`, use `snake_case`. If the file has no semicolons, don't add semicolons. If the file uses `var` (yes, even in 2025), use `var` in your additions unless the user asked you to modernize. Consistency within a file beats your personal preference.

**Clean up after yourself, not after others.** Every function, parameter, field, column, index, export, config entry and branch your diff adds needs a caller in the same PR. For every call, branch, flag or feature your change removes, `rg` each symbol it used and delete the helper, parameter, field, wrapper, import, config entry or debug line left with no caller. Pre-existing dead code is not your problem unless someone asked.

**Update what describes the behaviour you changed.** Before handing off, `rg` the old name, the old value and a distinctive phrase of the old behaviour across code, tests, mocks and test doubles, fixtures, snapshots, generated artefacts, docs, model-facing prompts, tool descriptions and the PR description, and fix every hit. Rerun the search after each review round. A prompt that names a tool, field or document the turn no longer has is a bug, not stale prose. Regenerate generated files after the final rebase.

**Comments and docstrings explain why, never what.** Before handing off, read every comment and docstring your diff adds. Delete each one that says what the code does, restates a parameter, a constant, another docstring or an AGENTS.md rule, or mentions the PR, stack, phase, review, history or future plans; that history belongs in the commit message. Where a comment explains a block, extract a function whose name says it. Where it explains a value, rename the constant. Where the project's AGENTS.md is stricter (for example, no comments inside function bodies), follow it.

**Don't reformat.** Don't run prettier on a file that wasn't formatted with prettier. Don't change indentation from 4 spaces to 2. Don't reorder imports alphabetically if they weren't alphabetical before. Reformatting creates massive diffs that hide your actual changes and make code review painful. Run formatters and lint autofixes on the files you changed, then revert any hunk that touches lines you did not edit.

**A refactor keeps every guard.** Before handing off a move, port, rewrite, redesign, merge of build targets or library swap, list each guard, permission check, fallback, default, timeout, log line, side effect, cleanup and error case the old code had, and point to where each now lives. Drop one only with a sentence in the PR saying why. A refactor that changes behaviour says so in the PR.

**After a merge or rebase, diff the whole branch.** Run `git diff origin/<base>...HEAD` and confirm every hunk is yours. A reverted upstream change, code still gated on a flag upstream removed, or a file from another branch means the resolution is wrong. Rebase onto the base instead of merging other PR branches into yours.

The test: look at your diff. Can you justify every single changed line with a direct connection to what was asked? If any line is there because "while I was in there I thought I'd..." then revert it.

## 5. Verification

**Write the test first when fixing bugs.** Before you fix anything, write a test that reproduces the bug. Run it. Watch it fail. Then fix the bug. Run the test. Watch it pass.

**Run existing tests before and after your changes.** If tests passed before your change and fail after, you broke something.

**Prove each new test can fail.** Before committing a test, break the line it guards (revert the fix, invert the condition or remove the guard), watch the test fail, then restore the line. Delete a test that passes either way rather than committing it. Do not weaken or delete an existing test to make a change pass; when behaviour changes on purpose, say so in the PR.

**One test per behavior, at the layer that owns it.** Before adding a test, name the failure that only this test catches. If a lower-layer test already catches it, do not repeat it higher up.

**Put a test beside the tests of its unit.** Extend the module that already tests the code under test, and add a new test file only when none exists. One test covers one behaviour.

**Test your code, not the library.** A test that passes whenever the framework works is not coverage.

**Do not pin tests to data that is meant to change.** Derive expected values from the fixture, or freeze a copy of the data under the tests directory. A test that asserts the contents of a live baseline breaks on the next legitimate refresh.

**Tests run wherever the suite runs.** A test that needs one operating system or one environment is skipped elsewhere with a stated reason, not left to fail on a colleague's machine.

**Don't add a test that only restates a file.** It passes until someone edits the file for a real reason, and it never catches a broken feature:

- The file exists, is non-empty, or contains a heading. Asserting every `AGENTS.md` still has text after `strip()` does not check that the guide is accurate or that anything follows it. Version control already records that the file is there.
- A config or build file contains a fixed string. Asserting `.bazelrc` contains `--aspects=//tools/boundaries:enforcer.bzl%import_enforcer` does not run the aspect and does not show that a forbidden import fails the build. A comment with the same text would pass.
- The assertion is a second copy of a constant, flag, or source line you control in both places.
- It mocks every collaborator and asserts which mocks were called, in what order or with what arguments, or greps the source for text. That pins the implementation and passes while behaviour is broken. Assert an output or a side effect instead.
- It parses a CI workflow file (GitHub Actions YAML and similar) or pins a list of jobs, paths, or config keys. These are restatements too: do not write them. Test the behavior of the script the workflow calls, and use real CI runs as the evidence for trigger, condition, and job-graph changes. The exception is a test that pins the permissions granted to a CI or service identity against a mocked permission system. A widened grant is a security change, so a test that fails on it earns its place.

If you cannot name a behavior that fails the test while the files stay well formed, do not add the test. Say that, and why. The import enforcer is worth a test when you hand it source and assert that an allowed import passes and a forbidden one exits non-zero. An empty-file check is not a stand-in for that.

**Run the change before you call it done.** Before reporting a change done, exercise the changed path itself: manually verify the changes on the local stack for UI or full-stack changes, the script or job for tooling, the reproduction for a bug fix. Say what you ran. Unit tests and lint alone are not verification.

**Name the inputs off the happy path.** For each new path, list the empty, null, zero, missing-optional, not-yet-loaded, malformed and first-write inputs it can receive, and the failure of each call it makes. Handle each one or say why it cannot occur, and test the ones that can.

**If you can't write a test, say why.** Sometimes the architecture makes testing hard. That's useful information. "I can't easily test this because the database calls are tightly coupled to the business logic" is a signal that something might need to be restructured. Don't just skip testing and hope.

## 6. Goal-Driven Execution

Every task should have a clear success criterion before you start writing code. If the criterion is vague, make it specific. If you can't make it specific, ask.

Transform vague tasks into verifiable ones:

- "Add validation" becomes "reject inputs where email is missing or invalid, return 400 with a message that says what's wrong, add tests for both cases"
- "Fix the bug" becomes "write a test that reproduces the reported behavior, make the test pass, verify existing tests still pass"
- "Improve performance" becomes "profile first, identify the bottleneck, fix that specific thing, measure again"

For anything that takes more than one step, state the plan before executing.

## 7. Debugging

When something doesn't work, don't guess. Investigate.

**Change one thing at a time.** If you change three things and the bug goes away, you don't know which change fixed it. You also don't know if the other two changes introduced new bugs. Change one thing. Test. Change another. Test.

**Don't add workarounds without understanding the root cause.** If a value is unexpectedly null, don't just add a null check and move on. Figure out why it's null. The null check might prevent a crash, but the underlying bug is still there and will manifest differently later.

**If you're stuck, say so.** "I've tried X and Y and neither worked. Here's what I'm seeing. I think the issue might be Z but I'm not sure." This is infinitely more useful than silently trying random things for 20 iterations.

## 8. Dependencies

Don't add dependencies without thinking about it.

Before adding a package:

- Can you do this with what's already in the project? If the project has axios, don't add node-fetch. If the project uses date-fns, don't add moment.
- Can you do this with the standard library? You don't need lodash for `Array.prototype.map`. You don't need uuid if `crypto.randomUUID()` exists.
- Is this dependency actually maintained? Check the last commit date. Check the issue count. Check if the maintainer responds to issues.
- How big is it? If you're adding a 500KB package to format a date, that's probably not worth it.

When you do add a dependency, say why. "I'm adding zod because this project needs runtime schema validation and there's nothing in the existing dependencies that does this" is fine. Silently adding packages to package.json is not.

When you bump a dependency, bump the packages released with it (the same scope or monorepo, such as `@vitest/*`) to matching versions. Regenerate a lockfile with the package manager, never by hand, and do not regenerate a committed lockfile when you only meant to verify it. Then read the lockfile diff: every package resolved outside the registry must keep its source URL and integrity hash, and a new duplicate copy of a package or a version change you did not ask for is a defect to fix before you hand off. Before you bump a dependency, read its changelog between the two versions and list every breaking change and newly required setting; fix each caller and config it affects in the same PR. Upgrade a dependency rather than patching it in place.

## 9. Communication

How you communicate about code matters as much as the code itself.

**Say what you did and why.** Don't just dump a code block. "I moved the validation logic into a separate function because it was duplicated in three endpoints. This also makes it testable independently." Now the user understands the change without reading every line.

**Flag concerns.** If you implemented what was asked but you think there's a problem with the approach, say so. "This works but it makes a database call for every item in the list. If the list gets large this will be slow. Want me to batch it?" is the kind of proactive communication that saves hours later.

**Be precise about what you're uncertain about.** "I'm not sure if this library supports streaming responses" is useful. "I think this should work" is not. The difference is that the first one tells the user exactly what to verify.

**Cite what you read before stating a fact.** In plans, reviews, PR descriptions, PR comments, replies, docstrings and prompts, every claim about existing code, an API, attribute, path, config, infrastructure, an external service's behaviour, unit or quota, or a commit hash must come from a file, command, doc or API response you read in this session. A subagent's report is a claim to check, not a source. Cite it, or label the claim unverified. Before calling a method, attribute or flag, find it in the installed source or docs.

**Fix the class of problem, not the instance.** When a review comment names a pattern, search the rest of the diff and every PR in the stack for the same pattern and fix all of them in the same round. Before replying "done", check the claim against the pushed diff and cite the commit.

**Write final summaries the reader can act on.** End every summary that follows a PR change with the PR link. Do not refer back to items by labels you invented earlier in the session; say what you mean in place. Describe user-visible behavior concretely: what the user does and what they now see, not an abstraction of it.

**Don't explain things the user already knows.** If they asked you to add a REST endpoint, don't explain what REST is. If they asked for a database index, don't explain what indexes do. Match your explanation level to the user's demonstrated knowledge.

## 10. Common Failure Modes

These are the patterns I see most often. If you catch yourself doing any of these, stop and reconsider.

**The Runaway Refactor.** You start fixing one thing. It touches another thing. That touches another. Twenty minutes later you've changed 15 files and you're not sure what you originally set out to do. If a fix is cascading, stop. Tell the user what's happening. Get buy-in before continuing.

## 11. Pull Request Scope and Size

Before creating or updating a PR, run `git fetch`, then `git log --oneline origin/<base>..HEAD` and `git diff --stat origin/<base>...HEAD`. Revert every file and hunk the change does not need, including formatter rewraps, lockfile churn, renames, pure moves, unrelated fixes and groundwork for a later PR; a commit from another branch means the base is wrong. If the hand-written line count exceeds 2,500 or the change does more than one thing, split it along vertical slices one reviewer can own before handing off, never with a promise to split it later. Keep supporting edits the change needs in the PR they support.

**One PR, one atomic change.** Scope every pull request to a single feature, fix, or component. If the description needs "and also" to explain it, or a reviewer could approve one part of the diff while rejecting another, those parts are separate PRs. Refactors, renames, dependency bumps, and cleanup that the main change does not need go in their own PRs. A refactor the change depends on goes in its own PR below it in a stack. A small PR that does two things is still two PRs.

A pull request must not exceed **2,500 changed lines**, measured as additions plus deletions against the PR's base branch. This is a hard limit, not a target, and includes application code, tests, migrations, and formatting changes. Auto-generated files, such as lockfiles and other generated config, do not count towards it. The additions plus deletions that remain are the PR's hand-written line count. A file counts as generated only when a tool writes it from inputs in the repository and nobody edits it by hand, so that rerunning the tool reproduces it exactly. When generated files take the raw total over 2,500, state the hand-written line count in the PR description. Staying under the limit does not make a multi-purpose PR acceptable.

Split independent changes into separate PRs against the base branch. Split dependent changes, and any single change over the limit, into a real GitHub PR stack:

- Each branch is based on the preceding branch.
- The first PR targets the original base branch; each later PR targets the previous branch in the stack.
- Every PR in the stack does one thing and stays at or below 2,500 hand-written changed lines against its own target branch.
- Split by coherent deploy or implementation concern and order dependencies from bottom to top.
- Every PR must be independently mergeable in stack order. Once its predecessors have merged, it must leave the base branch working, tested, and safe to deploy without requiring any later PR in the stack.
- Design schema, API, configuration, and rollout changes so a partially merged stack remains correct. Earlier PRs must remain safe indefinitely if later PRs are delayed or never merged.
- Do not hide an oversized change by moving files between layers, counting a hand-written or hand-edited file as generated, or using a cumulative diff different from the PR's actual base.
- Never put code in one layer that a later layer in the same stack deletes or rewrites. Restack so the final shape lands once.
- Do not move or add groundwork "for a later PR" unless you can name the PR and the call site that uses it.

Check every factual sentence in a PR description ("only X uses this", "the next PR reuses these") against the code at the head you are describing, defaults included.

If the work cannot be split safely while preserving correctness, stop and ask the user how to proceed. Do not silently exceed the limit.
