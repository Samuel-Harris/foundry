---
status: open
kind: workflow
pull_request: https://github.com/Samuel-Harris/foundry/pull/142
live_from: null
review_after_days: 7
baseline: 2026-12-02 to 2026-12-31
repos: Samuel-Harris/foundry
---

# Claude Code runs agents' commands in bash

On macOS, Claude Code runs its Bash tool in zsh, and agents write commands for bash.
In this repository's session files changed in the last 30 days, 41 tool results
failed on behaviour that only zsh has, 25 of them dated inside the baseline. In 19 an unquoted `--include=*.x` stopped `grep` before it ran, in
about 19 a glob matched nothing, and 2 were parse errors. Prose rules already told
agents how to cope. This trial changes the shell with a setting and shortens that prose.

The developer chose to start this while two trials are open, `2026-12-23-opus-5-6.md`
and `2026-12-24-phase-subagents.md`, against the rule of one batch at a time. Its
effect shows up in the error text of failed commands, which neither of the others
targets. All three change files in `packages/s-stack/`.

## Changes

### The Bash tool runs bash

- **What changed:** Claude Code took the shell from the developer's login shell, zsh.
  `/setup-sstack` now offers to set `CLAUDE_CODE_SHELL` to `/bin/bash` in the `env`
  block of `~/.claude/settings.json`. The setting covers every Claude Code session on
  the machine, subagents included. The developer's terminal stays on zsh.
- **Expected gain:** no tool result fails with `no matches found` or another
  zsh-only error, against 25 in the baseline.
- **Signs of harm:** a command fails because bash 3.2 lacks something zsh has, or
  because an alias or function from the zsh profile is missing, more than twice. A
  program that agents found under zsh is not on `PATH`, once.
- **To undo:** remove `CLAUDE_CODE_SHELL` from `~/.claude/settings.json`. Revert the
  "Shell" step and the description in
  `packages/s-stack/.apm/skills/setup-sstack/SKILL.md`, and the lines about the shell
  in `packages/s-stack/GUIDE.md` and `packages/s-stack/README.md`.

### The shell rules get shorter

- **What changed:** `sam-mode` told every session to run loops, list expansions and
  handbook commands through `bash`. It now says so only for a session whose shell is
  not bash. The `shell-commands` rule explained zsh's word splitting and variable
  modifiers. It now gives the form that works in both shells, and adds quoted
  patterns and the limits of bash 3.2.
- **Expected gain:** fewer commands wrapped in `bash -c`, and rules that are true in
  either shell.
- **Signs of harm:** a session still on zsh, or an agent in Cursor or Copilot, loses
  work to unsplit words or a variable modifier, more than once.
- **To undo:** the "Shell" section of `packages/s-stack/.apm/skills/sam-mode/SKILL.md`,
  `packages/coding-style/.apm/instructions/shell-commands.instructions.md` and its
  line in `packages/coding-style/README.md`.

## Local settings

Run `/setup-sstack` and accept its shell step, or add
`"CLAUDE_CODE_SHELL": "/bin/bash"` to the `env` block of `~/.claude/settings.json`.

## Verdict

Open.
