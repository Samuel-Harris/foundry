---
name: agents-md
description: Initialise a codebase with hierarchical AGENTS.md documentation, and update it as the code changes.
---

# AGENTS.md Skill

Give each directory that has at least one rule or trap an `AGENTS.md`. A directory with none gets no file, and neither does one ignored by `.gitignore` or the host's ignore file (e.g. `.cursorignore`).

## Template

Omit any empty section.

```markdown
<!-- Parent: {relative path to the nearest AGENTS.md above; omit this line in the root file} -->

# {Directory name}

{One or two sentences: what this directory is for. Omit when the name says it.}

## Rules

{Invariants and contracts that hold for every file here and that the code cannot show.}

## Traps

{Things a competent editor would get wrong: ordering constraints, files that must change together, generated files.}

## Where to read next

{Only for routing a task to a deeper AGENTS.md, skill or doc. Not a directory listing.}
```

## What a line must be

- **Verified** against the code, config or test that makes it true. If nothing enforces it, call it a convention.
- **Not visible in the code**, and not already enforced and explained by a hook or linter. No lists of files, dependencies or code patterns.
- **Concrete**: name the replacement, field, path or command.
- **Owned here**: link to a rule stated elsewhere instead of repeating it.

## Updating existing files

Remove lines the code no longer bears out. Preserve sections marked `<!-- MANUAL -->`. Every `<!-- Parent: -->` path must resolve.
