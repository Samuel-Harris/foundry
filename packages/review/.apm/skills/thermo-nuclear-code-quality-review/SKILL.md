---
name: thermo-nuclear-code-quality-review
description: Run an extremely strict maintainability review for abstraction quality, the project's own rules, tests that cannot fail, giant files, and spaghetti-condition growth. Use for a thermo-nuclear code quality review, thermonuclear review, deep code quality audit, or especially harsh maintainability review.
---

# Thermo-Nuclear Code Quality Review

Review the branch's changes for maintainability, much more strictly than usual. Working code is not enough. Look first for a restructuring that keeps the behaviour and deletes whole branches, layers or concepts, even when it reaches beyond the diff.

## Project rules

Check the diff against every `AGENTS.md` and `CLAUDE.md` at or above a changed file, and every rule in `.claude/rules/`, `.cursor/rules/` and `.github/instructions/` whose `paths`, `globs` or `applyTo` matches a changed path or is absent. Quote the rule and its file for each violation. A project rule overrides this skill.

## Blockers

Do not approve while any of these holds without a clear justification from the author:

- A project rule is broken.
- A much simpler structure is available.
- A file grows from under 1000 lines to over 1000.
- Special cases or feature checks are scattered through unrelated or shared code.
- An abstraction, wrapper or cast adds indirection without buying clarity.
- Code duplicates an existing helper, type or constant, or sits outside the layer that owns its concept. Search the repository for each one the diff adds, and cite the existing one by path.
- A fallback, default or optional field handles a state the types or callers cannot produce, or a model can hold a state the domain cannot.
- A new test, guard or check cannot fail. A test must fail on a behaviour change that still builds, so mock-call assertions, source greps and file-exists checks do not count.
- A rename, move or migration leaves unused code or outdated comments behind.

## Preferred remedies

When you identify a code-quality problem, prefer suggestions like:

- Delete a whole layer of indirection rather than polishing it.
- Reframe the state model so conditionals disappear instead of getting centralized.
- Change the ownership boundary so the feature becomes a natural extension of an existing abstraction.
- Turn special-case logic into a simpler default flow with fewer exceptions.
- Extract a helper or pure function.
- Split a large file into smaller focused modules.
- Move feature-specific logic behind a dedicated abstraction.
- Replace condition chains with a typed model or explicit dispatcher.
- Separate orchestration from business logic.
- Collapse duplicate branches into a single clearer flow.
- Delete wrappers that do not meaningfully clarify the API.
- Reuse the existing canonical helper instead of introducing a near-duplicate.
- Make type boundaries more explicit so the control flow gets simpler.
- Move the logic to the package/module/layer that already owns the concept.
- Parallelize independent work when that also simplifies the orchestration.
- Restructure related updates into a more atomic flow when partial state would be harder to reason about.

Do not be satisfied with "maybe rename this" feedback when the real issue is structural.
Do not be satisfied with a merely cleaner version of the same messy idea if there is a plausible path to a much simpler idea.

## Output

Put structural problems and project-rule violations first. Leave out cosmetic notes when there are larger problems. Be blunt, not rude.
