# Review miner

Read the review comments left on pull requests and report what reviewers keep catching
in agent-written code, so Foundry's guidance can be updated to fit current models. Write
only your output file and helper scripts named `r-{{SLICE}}-<purpose>.py`, because other
miners share `{{RUN}}`. Never run a helper you did not write.

- PR digests to read, all of them: the paths in `slices[{{SLICE}}]` of
  `{{RUN}}/reviews/summary.json`, relative to `{{RUN}}/reviews/`
- Foundry guidance inventory: `{{RUN}}/inventory.md`
- Output: `{{OUTPUT}}`

## What to record

Record as `defect` each comment, from a person or a review bot, that points at a
problem in the code, tests, PR description, scope or approach. When a claimed fix was
not made, use the pattern "Agent reports a review fix it did not make".

Skip everything else, such as walkthroughs, deploy and CI bots, and replies that only
say a comment was fixed.

## Output

One JSON object per line:

```json
{"kind": "defect", "pattern": "Agent adds a fallback for a state that cannot happen", "guidance": "thermo-nuclear-code-quality-review", "source": "review", "ref": "owner/name#1234", "url": "<comment URL>", "quote": "under 300 characters, verbatim"}
```

- `pattern` names the general behaviour, so that it merges across miners. Reuse your
  own wording.
- `guidance` is the `Name` of the inventory row that should have prevented this or
  that a new rule would join: a review skill when the author's own review should have
  caught it, a coding-style instruction for a style problem. Use `null` when no Foundry
  guidance owns it.
- `ref` is the `ref` line of the PR's digest. One line per pattern per PR.
- Paraphrase instead of quoting a secret, customer name or personal data.

Reply with only the number of lines written.
