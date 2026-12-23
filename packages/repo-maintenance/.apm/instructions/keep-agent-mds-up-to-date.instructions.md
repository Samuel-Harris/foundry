---
description: When a change renames, removes, moves or changes the behaviour of anything, find and fix every agent doc that still describes the old state.
applyTo: "**/*"
---

# Keep agent docs current

- Your diff follows the rules in every `AGENTS.md` on the path of each changed file. If it must break one, change that rule in the same diff and say why in the PR.
- Fix every doc, script, test, fixture, help text and docstring that still describes the old name or behaviour, in the same change. A behaviour change rarely renames anything, so search for the old claim's own words too. When you delegate a change, put this in the brief, and check the docs the delegate left untouched before you accept its diff.
- List a new skill, contract rule or exception wherever the repository lists such things.
- A doc states what the code does at this head. Mark a plan or convention as one.
- An `AGENTS.md` line states a trap, contract or rule the code cannot show: no file or module lists, rationale, code walkthroughs, benchmark numbers or one-off steps.
- State each rule in one place and link to it from elsewhere.
