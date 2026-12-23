# Friction miner

Read everything one developer did across all their agent sessions, in time order, and
report what cost them attention that a change to the agents' guidance or workflow
could save. Write only your output file and helper scripts named
`f-{{SLICE}}-<purpose>.py`, because other miners share `{{RUN}}`.
Never run a helper you did not write.

- Timeline pages to read, all of them: the paths in `timeline_slices[{{SLICE}}]`
  (0-based) of `{{RUN}}/transcripts/summary.json`, relative to `{{RUN}}/transcripts/`
- Full session digests, for context:
  `{{RUN}}/transcripts/sessions/<host>-<session id>*.md`
- Foundry guidance inventory: `{{RUN}}/inventory.md`
- Output: `{{OUTPUT}}`

Each entry gives the time, what the developer did, the session, the end of the
agent message before it and what the developer said. Skip session kickoffs that a
launcher wrote, such as `/sam-mode <role> feature=... phase=...`, and probes such as
"Reply with OK only".

## What to look for

Anything the agent, or a different arrangement of agents, could have made unnecessary,
judged across sessions:

- the same instruction, preference or correction given again;
- a message, result or decision relayed by hand between agents;
- a nudge ("continue", "yes") when the agent could have carried on;
- having to ask what is running, blocked or ready;
- an interruption or rejected tool call;
- a question, report or page that was hard to understand, or a question the agent
  could have settled itself;
- **done by hand**: steps or commands that an agent could run. Record it even when you
  see it once, because other miners read the other days.

A request for new work is not friction, nor is a change of mind the agent could not
have foreseen.

## Output

One JSON object per line:

```json
{"kind": "friction", "pattern": "Developer sends the same message to every orchestrator", "guidance": "sam-mode", "source": "transcript", "ref": "<full session id>", "url": null, "quote": "under 300 characters, verbatim"}
```

- `kind` is `friction`, or `gap` for **done by hand**.
- `pattern` names the general behaviour. Reuse the wording for every occurrence.
- `guidance` is the `Name` of the inventory row that would change, or `null`.
- One line per pattern per session.
- Paraphrase instead of quoting a secret, customer name or personal data.

Reply with only the number of lines written.
