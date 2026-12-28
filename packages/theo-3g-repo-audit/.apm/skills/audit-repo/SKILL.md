---
name: audit-repo
description: "Audit a repository with Theo's Codebase Speed Playbook: nine numbered phases covering agent-history retention, compute bottlenecks, slow tool calls, a hidden 10x win hunt, evals from history, a slop audit, cost and wait time, a useless-test purge and faster CI. Lists the phases, asks which to run, reports ranked and measured findings, then builds only the wins the user agrees as draft PRs. Use for /audit-repo, 'audit this repo', 'run Theo's playbook', or a request to make a codebase, its tests or its CI faster or cheaper for people and agents."
---

# Audit repo

`<skill>` is this skill's directory. Run from the root of the repository to audit.

## 1. Choose phases

Show this table, then ask which phases to run. The user may answer with numbers, a
list, a range such as `6-9`, or "all of them". Do nothing else until they answer.

| # | Phase | Finds | Cost | PR label |
| --- | --- | --- | --- | --- |
| 1 | [Keep agent history](playbooks/keep-agent-history.md) | Harnesses that keep less than six months of history | Light | |
| 2 | [Compute bottlenecks](playbooks/compute-bottlenecks.md) | Where agents ran short of CPU, RAM or machines | Light | `COMPUTE WINS` |
| 3 | [Slow tool calls](playbooks/slow-tool-calls.md) | Tool calls agents waited on, and what could be 10x faster | Light | `TOOL CALL WINS` |
| 4 | [Hidden 10x win hunt](playbooks/hidden-10x-win-hunt.md) | A 10x performance win in the runtime | Heavy | `10WH (10x Win Hunt)` |
| 5 | [History into evals](playbooks/history-into-evals.md) | Recurring agent failures worth an eval | Heavy | |
| 6 | [Slop audit](playbooks/slop-audit.md) | Junk code LLMs added, read file by file | Heavy | |
| 7 | [Cost and wait time](playbooks/cost-and-wait-time.md) | What costs money or makes users wait | Heavy | |
| 8 | [Useless test purge](playbooks/useless-test-purge.md) | Slow, flaky and junk tests | Heavy | |
| 9 | [Faster CI](playbooks/faster-ci.md) | CI at least 2x faster, aiming for 4x | Light | `CI Win` |

A light phase is scripts and API calls, and takes minutes. A heavy phase fans out
many subagents or runs the test suite repeatedly. Before starting one, say what it
will cost.

Run the chosen phases in number order. Phases 2, 3 and 5 read agent history, so they
see only what phase 1 finds still on disk.

## Ground rules

These hold in every phase.

- **Report first.** Until the user agrees a finding in step 4, change nothing: no
  code, configuration, settings, branches or PRs.
- **Audit the default branch.** Resolve it, never assume it. When the checkout is on
  another branch or behind, read code with `git show origin/<default>:<path>` and CI
  files from the host, and say so in the coverage notes.
- **No number, no finding.** Measure what happens today and say how you measured it.
  Label an estimate as one. When the cost is measured but the saving cannot be,
  `expected` says `measure first`. History phases cover the last 30 days, or all that
  survives when that is less.
- **Measure without changing the checkout.** Time a command that writes files in a
  `git archive` copy under `$RUN`.
- **Rank every finding** by size of win and by risk, each high, medium or low.
- **Challenge every finding.** When a phase has drafted its findings, give them and
  their evidence, without your reasoning, to one separate subagent whose job is to
  prove each wrong: it rechecks the numbers, looks for another explanation, and
  searches open and closed PRs for an earlier attempt. It returns `survives`, `corrected` or `dropped` for each. Apply
  its corrections to the numbers, the proposal and the risk, and record what was
  dropped with the reason.
- **Gated findings.** Anything that deletes code, tests or data, or touches billing,
  auth or migrations, is built only when the user approves that exact list or change
  in so many words.
- **Builds are draft PRs.** Branch from the default branch. Never push to it, and
  never merge a PR.
- **History is private.** Read only this repository's sessions, worktrees included.
  Quote at most a line or two, and put no transcript text in a PR.

## 2. Run the phases

```bash
RUN=$(mktemp -d)
```

Print the path and use it literally afterwards, since a shell variable may not last
between commands.

For each chosen phase, read its playbook and follow it. Run phase 1 first when it is
chosen. The others may run side by side, each in its own subagent, in the background
where the host supports that. Keep transcripts and file dumps out of your own
context. Each phase writes `$RUN/findings/<number>.json`, such as `3.json`, in the
shape [`references/report-data.md`](references/report-data.md) defines.

Phases 2, 3 and 5 read the same sessions. Extract the tool calls once, as
[`references/agent-history.md`](references/agent-history.md) describes, and share the
result.

When a phase cannot run here, such as a test purge in a repository with no tests,
record it as `not applicable` with the reason and go on.

When the phases are done, merge findings that share a cause. Keep one, name the other
phases on it, and do not add their savings together.

## 3. Publish the report

Build the report object that `references/report-data.md` defines, then copy a template
and replace its `__TITLE__` and `__REPORT_JSON__` tokens.

- **Claude Code.** Fill [`references/report.html`](references/report.html) and publish
  it with the Artifact tool, icon `checklist`.
- **Cursor.** Fill [`references/report.canvas.tsx`](references/report.canvas.tsx) and
  write it as a canvas, following the host's canvas skill.
- **Elsewhere.** Fill the HTML and give the user its path.

Give the link with the phases run, the number of findings and the coverage notes. Say
that the page is for reference and the interview covers everything they need to
decide.

## 4. Interview

Take the findings one at a time, biggest win and lowest risk first. Open each with
today's behaviour and its number, the proposal, the one or two strongest pieces of
evidence, what it could make worse and your recommendation. The user must be able to
answer without opening the page. Use the host's structured-question tool where there
is one.

Record each answer on its finding in `$RUN` as it is given: `agreed`, `changed` with
what was agreed, or `declined`. When an answer changes the proposal, restate it until
you both mean the same thing. A finding the user has not answered is not agreed.

## 5. Build what was agreed

For each agreed finding:

1. Give it its own subagent and its own branch, in its own worktree where the host
   supports that.
2. Build the change, then measure again the way the baseline was measured.
3. When the number did not improve, open no PR and report what happened.
4. Open a draft PR that follows the repository's own PR conventions. Its description
   starts with the phase's label from the table, when it has one, then the before and
   after numbers, how they were measured, and the risk.

A playbook's **Build** section adds to these steps or replaces them.

## 6. Reply

Publish the page again with the answers on it. Reply with every PR opened and its
label, win and risk, then what was declined, what still waits for approval, and the
`$RUN` path. That folder holds transcript text, so say that the user can delete it.
