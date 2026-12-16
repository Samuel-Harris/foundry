---
description: When a change renames, removes, moves or changes the behaviour of anything, find and fix every agent doc that still describes the old state.
applyTo: "**/*"
---

# Keep agent docs current

Before finishing, check your diff against the rules in each `AGENTS.md` on the path of every file you changed (layer boundaries, cross-feature imports, where database or loading code may live). If the change must break one, change the rule in the same diff and say why in the PR.

Before you finish a change that renames, removes, moves or changes the behaviour of a file, symbol, command, config key, setting, permission, workflow job or test check:

1. Search the whole repository, not only markdown, for each old name: `rg -n '<old name>'`. Scripts, tests, fixtures, help text and docstrings that name it are in scope.
2. A behaviour change rarely renames anything, so a name search misses it. Also read every `AGENTS.md` from each changed file's directory up to the root, every doc or runbook the diff touches, and `rg` for the old claim's own words (the old count, default, state or outcome). Fix each line that still states the old behaviour in the same change.
3. When you delegate a change, put this search in the delegate's brief, and check the docs it left untouched before accepting its diff.
4. If you added a skill, contract rule or exception, add it wherever the repository says such things are listed.

Every doc sentence you add or edit must match the code at this head. Before writing "X already uses Y", "every X does Y" or "run Z to do W", open the code or config that makes it true and check that the command, option or path exists and is reachable as written. A claim you cannot find in code is a plan or a convention: say so, or leave it out.

After editing a doc, reread the whole section you changed, not only your line. Fix any sentence that now contradicts your edit, and check that your wording keeps every point the old text made.

Internal changes that no doc mentions need no doc edit.

A line you add to an `AGENTS.md` states a trap, contract or rule the code cannot show. Do not add file or module lists, rationale, walkthroughs of what the code does, benchmark numbers or one-off steps; those belong in docstrings or the PR. If a list would go stale when a module is added, write the single trap it exists to warn about instead.

State each rule in one place. Before adding a rule to a doc, docstring or file header, `rg` for it; when it already has an owner, link to that owner instead of restating it.
