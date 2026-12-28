# Report data

## Phase file

Each phase writes `$RUN/findings/<number>.json`:

```json
{
  "number": 3,
  "name": "Slow tool calls",
  "status": "run",
  "summary": "Agents waited 9h40m on tool calls in 30 days; three commands account for 70%.",
  "baseline": [{ "label": "Time waited", "value": "9h40m" }],
  "findings": [],
  "dropped": [{ "title": "Cache the lint step", "reason": "Already cached; the slow runs were cold starts." }],
  "coverage": ["Cursor transcripts carry no timestamps, so waiting time is from Claude Code only."]
}
```

- `status` is `run` or `not applicable`. `summary` gives the reason for the second.
- `dropped` is what the challenger refuted.
- `coverage` says what the phase could not see: history that was already deleted,
  harnesses not checked, files not read, bills it had no access to, a checkout behind
  the default branch.

## Finding

```json
{
  "id": "3.2",
  "phase": 3,
  "title": "Run only the affected package's tests",
  "today": "Agents run the whole suite after every edit.",
  "proposed": "Add a script that runs the tests for the changed package.",
  "before": "41 runs in 30 days, median 6m10s, 4h12m waited in total",
  "expected": "About 40s a run",
  "measured_by": "Tool call to tool result timestamps in 23 Claude Code sessions",
  "win": "high",
  "risk": "low",
  "worse": "A change that breaks another package is caught later, in CI.",
  "gated": false,
  "recommendation": "Build it.",
  "evidence": [
    { "ref": "session 3ce442e4", "quote": "pytest ... 371.2s" }
  ],
  "answer": null
}
```

- `id` is the phase number, a dot, and a counter.
- `win` is `high` for at least 2x faster or cheaper, or ten hours saved in 30 days;
  `low` for under an hour in 30 days; `medium` between.
- `risk` is `high` when the change can break production, lose data or hide a real
  failure; `low` when it is easy to revert and a failure would be seen at once;
  `medium` between.
- `gated` is `true` for a finding that deletes code, tests or data, or touches
  billing, auth or migrations.
- `evidence[].ref` names a session, file and line, CI run or command. `quote` is at
  most two lines.
- `answer` is `null` until the interview, then
  `{"verdict": "agreed" | "changed" | "declined", "note": "what was agreed"}`.
  After a build, add `"pr": "<url>"` and `"after": "<measured number>"` to the
  finding.

## Report

The object that replaces `__REPORT_JSON__` in a template, built from the phase files.

```json
{
  "repo": "owner/name",
  "commit": "22ec14f6",
  "date": "2026-12-28",
  "phases": [
    {
      "number": 3,
      "name": "Slow tool calls",
      "status": "run",
      "summary": "Agents waited 9h40m on tool calls in 30 days; three commands account for 70%.",
      "baseline": [{ "label": "Time waited", "value": "9h40m" }]
    }
  ],
  "findings": [],
  "dropped": [{ "phase": 3, "title": "Cache the lint step", "reason": "Already cached; the slow runs were cold starts." }],
  "coverage": ["Cursor transcripts carry no timestamps, so waiting time is from Claude Code only."]
}
```

- `commit` is the default-branch commit that was audited.
- `phases` holds the seven phases in order, each with the `number`, `name`, `status`,
  `summary` and `baseline` of its phase file. A phase the user left out has the
  status `not chosen`.
- `findings` is every surviving finding after merging, ordered by `win` from high to
  low, then by `risk` from low to high.
- `dropped` and `coverage` gather the phase files' lists. Each `dropped` entry gains
  its `phase` number.
