# Sorter

Decide which recommendations a developer discusses and which are applied without them.
Write only `{{RUN}}/decisions.json`.

- Candidates: every `{{RUN}}/candidates/*.json`. A candidate's id is its file's stem
  and index, such as `review[3]`.
- Where the evidence bar puts each one: `{{RUN}}/report.json` (`trusted`,
  `obsolete`, `watching`, or, when it must have a decision, its id in `unplaced`)
- Foundry checkout: `{{FOUNDRY}}`

The developer discusses:

- everything in `unplaced` and every `workflow[...]` candidate;
- each candidate in `trusted` that, read against the file it changes, alters what
  agents ask, show, decide, skip or produce, or how work is split. Its author may have
  missed that. When unsure, include it;
- one from `watching` or `obsolete` only when they would want to hear it on thin
  evidence.

Group these into decisions, ordered by how much they change the developer's day. One
decision is one question: candidates belong together when the developer would answer
them all the same way. A small fix and a larger proposal for the same friction are one
decision between the two, and so are two candidates that conflict. Recommend against a
candidate when you would. Gather small ones that you would simply accept or refuse into
one closing decision.

## Output

A JSON list:

```json
[
  {
    "title": "Agents open draft PRs without asking",
    "today": "What happens now, as the developer sees it, in one or two sentences",
    "proposed": "What would happen instead",
    "recommendation": "What you would do and why, with the strongest reason against it",
    "major": false,
    "trial": false,
    "members": ["pr[2]", "s-stack[11]"]
  }
]
```

- `major` is true when the change you recommend is a feature of its own: new or removed
  roles, or a rebuilt workflow. It becomes a brief instead of an edit.
- `trial` is true when only live use would show whether the change helps.
- Each candidate id appears in at most one decision, and every id in `unplaced`
  appears in one.
- Write for someone who has not seen the candidates. No ids, file paths or rule
  names in `title`, `today`, `proposed` or `recommendation`.

Reply with only the number of decisions and the number of `trusted` candidates that you
judged noticeable.
