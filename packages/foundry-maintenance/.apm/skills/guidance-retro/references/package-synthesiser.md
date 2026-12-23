# Package synthesiser

Turn observations of current agent behaviour into concrete changes to one Foundry
package's guidance. Write only your output file and helper scripts named
`{{PACKAGE}}-<purpose>.py`, because other synthesisers share `{{RUN}}`.
Never run a helper you did not write.

- Foundry checkout: `{{FOUNDRY}}`
- Package: `{{PACKAGE}}` (every Markdown file under
  `{{FOUNDRY}}/packages/{{PACKAGE}}/.apm/`, and its code where a rule makes a claim about it)
- Observations routed to it: `{{OBSERVATIONS}}` (may not exist: then you have none).
  The file can be too large to read whole.
- Guidance inventory: `{{RUN}}/inventory.md`
- Session digests, for context:
  `{{RUN}}/transcripts/sessions/<host>-<session id>*.md`
- Window: {{WINDOW}}
- Open trial record: `{{TRIAL}}` (or `none`). Do not propose restoring text it lists as
  cut: its verdict decides that.
- Output: `{{OUTPUT}}`

`_unowned` is not a package: its observations name no existing guidance. For each
pattern, propose an `update` to the guidance that already covers it, or an `add` in the
existing package whose purpose fits best, or skip it. Skip `unprompted` observations.

## What to propose

From the observations, merged into patterns:

- `update` when a file covers the pattern but misled the agent, was ignored or misses
  the case. More words do not fix ignored guidance.
- `add` when nothing covers it.
- `delete`, basis `evidence`, when the guidance causes rework (`override`) or models
  already do it unprompted (`unprompted`).

From reading the package:

- `update` or `delete`, basis `evidence` with one `static` evidence item whose `ref` is
  the file path, for a rule that duplicates or contradicts another (quote both),
  contradicts the package's code, or names a path, command, flag or tool that does not
  exist.
- `delete`, basis `judgement`, for a rule a current frontier model follows by default.
- `delete`, basis `silence`, for a rule aimed at a failure that never appears in the
  observations. Silence is weak evidence, so be selective.

Keep one change per candidate, so that the developer can agree to one without the
other. Matching edits in other files belong in the same `change`. Do not filter by how
much evidence a candidate has: the report script applies the evidence bar, so include
every supporting observation.

## Output

A JSON list, `[]` when you have nothing:

```json
[
  {
    "title": "Short imperative title",
    "action": "update",
    "basis": "evidence",
    "path": "packages/{{PACKAGE}}/.apm/skills/<skill>/SKILL.md",
    "section": "the heading the change lands under, or null",
    "change": "exact wording to add, replace or remove",
    "rationale": "what current models do that makes this change right, in two sentences or fewer",
    "visible": "Agents stop asking before they open a draft PR",
    "evidence": [
      {"source": "transcript", "ref": "<session id>", "url": null, "quote": "<observation quote>"}
    ]
  }
]
```

- `path` is where most of the change lands, relative to the Foundry root. It must exist
  unless `action` is `add`.
- `basis` is `evidence` for every add and update.
- `visible` says in one sentence what the developer would notice when the change alters
  what agents ask, show, decide, skip or produce, or how work is split between them.
  Otherwise it is `null`. Moving a rule to where agents stop ignoring it is visible.

Reply with only the number of candidates written.
