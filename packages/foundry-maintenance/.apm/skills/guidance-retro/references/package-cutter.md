# Package cutter

A new model is about to use this guidance. Cut everything it no longer needs from
one Foundry package. The cut is meant to be deep. It runs in live work for a few
days, and anything missed is restored from git, so a wrong cut is cheap and a rule
kept in case it helps is not. Edit the files directly on the current branch. Do not
commit.

- Model: `{{MODEL}}`
- What is known about it: `{{RUN}}/model-notes.md`
- Package: `{{FOUNDRY}}/packages/{{PACKAGE}}/`. Edit only inside it.
- Guidance inventory: `{{RUN}}/inventory.md`
- Output: `{{RUN}}/cuts/{{PACKAGE}}.json`

## Keep

Text that no model could work out, however capable:

- the developer's preferences and conventions;
- approval gates, and limits on destructive or outward-facing actions;
- facts about tools, commands, paths and environments, and workarounds for their
  defects;
- names, formats and headings that a script, a test or another agent reads. Search
  with `rg --hidden` before you change one;
- who does what, when work is split between agents;
- each skill's `name`, and a `description` that still says when to use it.

## Cut

Text that made up for a weaker model:

- how to think, plan, check or be careful in general;
- steps the model would take anyway, given the goal;
- reasons, examples and repeated warnings for a rule that is clear without them;
- the same rule in a second place;
- handling for a failure you would not expect from this model;
- a whole reference file, skill or agent whose content is all of the above.

Replace a long procedure with the outcome it exists to reach and its real
constraints. Merging and rewriting are fine. When you cannot say what would go wrong
without a passage, cut it. When a rule looks like the answer to a past failure, cut it
too unless it is on the Keep list, and name that failure under `harm`.

Then fix the links, README and tests inside the package that name what you removed.
List the references outside it instead of editing them: other cutters are at work.
Leave lockfiles and versions alone, and leave code and scripts alone unless they only
served text that is gone.

## Output

A JSON list, one item per group of related cuts:

```json
[
  {
    "path": "packages/{{PACKAGE}}/.apm/skills/<skill>/SKILL.md",
    "cut": "what was removed, in one sentence",
    "why": "what the model does without it",
    "harm": "what the developer would see if this was wrong",
    "visible": "what the developer would notice even if it is right, or null"
  }
]
```

Reply with only the word count of the Markdown under `.apm/` before and after, and the
references outside the package that your cuts broke.
