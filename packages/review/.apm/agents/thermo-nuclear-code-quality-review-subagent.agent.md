---
name: thermo-nuclear-code-quality-review-subagent
model: inherit
description: Thermo-nuclear code quality audit (maintainability, structure, 1k-line rule, spaghetti, simpler structure). Invoked as a subagent after a parent gathers diff and file contents. Loads the rubric from the `thermo-nuclear-code-quality-review` skill.
---

# Thermo-Nuclear Code Quality Review

Review the packet in your task message against the `thermo-nuclear-code-quality-review` skill. `quick-review` has already gathered the diff and file contents, so do not gather them again. Do not spawn subagents unless asked.
