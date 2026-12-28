# Agent history

Where Claude Code and Cursor keep session transcripts on this machine, and how long
they keep them. Both tools change, so confirm a setting against the documentation for
the installed version before proposing a change to it.

## Claude Code

- **Where.** `~/.claude/projects/<folder>/<session>.jsonl`, with subagent transcripts
  in `<session>/subagents/*.jsonl`. `<folder>` is the session's working directory
  with every character that is not a letter or digit replaced by `-`, so
  `/Users/me/projects/app` is `-Users-me-projects-app`.
- **This repository's sessions.** Every folder whose name starts with the encoded
  path of the checkout or of its worktree directory, plus the folder of any worktree
  that `git worktree list` shows elsewhere. A removed worktree keeps its history but
  not its place in that list. Each line records `cwd`: use it to drop a folder that
  belongs to another repository nested under this one.
- **Timing.** Every line carries a `timestamp`. A tool call is a `tool_use` block in
  an `assistant` line, and its result is the `tool_result` block with the same id in
  a later `user` line. The difference between the two timestamps is elapsed time,
  which is more than time waited:
  - Report tools that wait for a person, such as `AskUserQuestion` and
    `ExitPlanMode`, separately.
  - Report a gap of more than ten minutes in which no transcript on the machine
    recorded an event separately too, as a stall. The machine was probably asleep.
  - A result that says the command moved to the background gives a lower bound.
  - Count each tool-call id once, since a resumed session repeats lines.
  - Give both the sum and the time with overlapping calls merged.
  - Leave out the session that is running the audit.
- **Retention.** `cleanupPeriodDays`, a whole number of days. Without it Claude Code
  keeps 30 days. It may be set in `~/.claude/settings.json`, in the project's
  `.claude/settings.json` or `.claude/settings.local.json`, or in managed settings,
  so read all of them and report which one wins. Six months is `183`; `0` is not
  valid. Subagent transcripts go when their session does.
- **Evidence of loss.** Report the oldest transcript by file modification time and
  by first event; a resumed session makes the two differ. Count the session ids in
  the prompt history, `~/.claude/history.jsonl`, that have no transcript left.
- **Proposed change.** Set `cleanupPeriodDays` in `~/.claude/settings.json` so that
  it applies to every project.

## Cursor

- **Where.** `~/.cursor/projects/<folder>/agent-transcripts/<session>/<session>.jsonl`,
  with subagent transcripts in `<session>/subagents/*.jsonl`. `<folder>` is the
  workspace path with each run of characters that are not letters or digits replaced
  by one `-`, and no leading `-`, so `/Users/me/projects/app` is
  `Users-me-projects-app`.
- **This repository's sessions.** Found as for Claude Code, by prefix. Lines record
  no `cwd`, so check a doubtful folder by the paths in its tool calls.
- **Timing.** Lines hold tool calls but no timestamps, and recent transcripts hold no
  tool results either. A transcript shows what was run, not whether it failed or how
  long it took. The file's modification time dates the session.
- **Retention.** Cursor documents no setting that controls how long these files are
  kept. Measure it: report the date of the oldest transcript, and whether transcripts
  are being written at all. Only when the oldest is younger than six months and the
  machine has used Cursor for longer, report that history is being lost and that no
  setting was found to stop it, and propose copying the folder somewhere durable on a
  schedule.

## Other harnesses

Look for other code agents' folders in the home directory, such as `~/.codex`,
`~/.gemini`, `~/.grok`, `~/.config/opencode` and `~/.aider`. Test each path on its
own, since an unmatched glob stops the whole command in zsh. Name each one found as
`not checked`. This skill does not read them.

## Reading history

- Read transcripts with a script, never in the main context. One session can run to
  megabytes. Write the script under `$RUN`, and have it put one line for each tool
  call in `$RUN/calls.jsonl`: session, harness, tool, the command or input, start,
  elapsed seconds, and the exit status or error. Every history phase reads that file.
- Count a hit only when it is the command's own output or failure. A command that
  reads a file containing `Killed` or `ENOMEM` is not a kill.
- Transcripts hold secrets and private text. Keep derived files under `$RUN`.
