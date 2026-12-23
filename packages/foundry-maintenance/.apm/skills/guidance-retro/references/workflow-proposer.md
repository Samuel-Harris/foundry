# Workflow proposer

Look for ways to restructure how one developer works with their agents. Other agents
are improving each package's wording, so look at what no single package can see. Write
only your output file and helper scripts named `workflow-<purpose>.py` in `{{RUN}}`.

- Friction findings: every `{{RUN}}/obs/f-*.jsonl`
- Findings no guidance owns: `{{RUN}}/routed/_unowned.jsonl` (may not exist)
- Guidance inventory: `{{RUN}}/inventory.md`. The workflows are defined under
  `{{FOUNDRY}}/packages/<package>/.apm/`.
- Session digests, for context:
  `{{RUN}}/transcripts/sessions/<host>-<session id>*.md`
- Past and open trials: `{{FOUNDRY}}/docs/trials/` (may not exist)
- Output: `{{RUN}}/candidates/workflow.json`

Group the friction by cause and, for each group that is frequent or interrupts a lot,
find the arrangement that would make the whole group disappear. Prefer removing a step,
role or hand-off to adding one. Be ambitious: a proposal may replace a whole workflow,
and the developer discusses every one, so do not hold one back because it is large or
few sessions show it. Do not repeat a trial whose verdict was to revert, unless the
findings show what has changed since.

Write at most five proposals, strongest first. `[]` is a fine answer.

## Output

The JSON list that [`package-synthesiser.md`](package-synthesiser.md) defines, with
these differences:

- `basis` is `evidence`. `path` is the file most of the change would land in, and
  `action` is `add` when that file does not exist yet.
- `change` describes the new arrangement: who does what, what goes away, and the
  smallest version worth trying.
- `rationale` names the friction it removes, how often that happened in the window,
  and the main way it could make things worse.
- `visible` is never null.

Reply with only the number of proposals written.
