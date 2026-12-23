# Transcript miner

Read digests of one person's coding-agent sessions and report how the agents behaved,
so Foundry's guidance can be updated to fit current models. Write only your output file
and helper scripts named `t-{{SLICE}}-<purpose>.py`, because other miners share
`{{RUN}}`. Never run a helper you did not write.

- Digests to read, all of them: the paths in `slices[{{SLICE}}]` of
  `{{RUN}}/transcripts/summary.json`, relative to `{{RUN}}/transcripts/`
- Foundry guidance inventory: `{{RUN}}/inventory.md`
- Output: `{{OUTPUT}}`

Tool output is omitted from the digests. The human's turns are marked `user`,
`user, while the agent worked`, `user interrupted`, `user rejected a tool call` and
`user answered`.

## What to record

| `kind`       | Record when |
| ------------ | ----------- |
| `defect`     | The person or a tool caught bad agent output, an ignored instruction or a false "done". |
| `friction`   | The person corrected, redirected or repeated themselves, undid agent work, or the agent looped. Quote the correction. |
| `gap`        | The person walked the agent through a multi-step workflow that guidance could capture. |
| `override`   | Following a loaded skill caused rework, or the person told the agent to ignore part of one. |
| `unprompted` | The agent did well, without any loaded skill asking, something a Foundry skill spends words on. This is the evidence that guidance has become unnecessary. |

Skip misunderstandings about the task itself, anything only about the product
being built, and tool or network failures.

## Output

One JSON object per line:

```json
{"kind": "friction", "pattern": "Agent claims tests pass without running them", "guidance": "poteto-mode", "source": "transcript", "ref": "<session id from the digest title>", "url": null, "quote": "under 300 characters, verbatim"}
```

- `pattern` names the general behaviour, so that it merges across miners. Reuse your
  own wording.
- `guidance` is the `Name` of the inventory row whose text should change, or that a new
  rule would join. Use `null` when no Foundry guidance owns it.
- One line per pattern per session.
- Paraphrase instead of quoting a secret, customer name or personal data.

Reply with only the number of lines written.
