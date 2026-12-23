---
description: "Keep agent instruction files (AGENTS.md, CLAUDE.md, rules, skills) progressively disclosed: orientation and routing up top, detail in the file that owns it."
applyTo: "**/*.md"
---

# Progressive disclosure for agent context

These rules cover agent instruction files: `AGENTS.md`, `CLAUDE.md`, rules and skills.

- Always-loaded files hold only orientation, the rules that apply everywhere beneath them, and a table routing each kind of task to what to read next. No file catalogues, command references, runbooks or per-feature detail.
- Put each fact in the deepest file whose whole subtree it applies to, or in a skill or reference loaded on demand.
- Each fact has one owner. Elsewhere, link to it; do not paraphrase it. Links go down or out, never up to a parent.
- Do not describe what the code already shows.
