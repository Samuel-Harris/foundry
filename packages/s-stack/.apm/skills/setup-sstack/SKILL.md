---
name: setup-sstack
description: Set Claude Code up for s-stack runs, to cut their spend and their failed shell commands without lowering quality. With the user's approval, sets the main conversation's prompt cache to one hour and the Bash tool's shell to bash, and writes the sstack-models rule that names the model for s-stack's phase agent, PR creator and exploration subagents and the model each main session starts on. Use for /setup-sstack, "configure s-stack models", running agents' commands in bash instead of zsh, or reducing s-stack's cost.
---

# Setup sstack

Set the prompt cache and the Bash tool's shell for s-stack in Claude Code, which s-stack requires, and the models its subagents and main sessions start on. Each step shows the user what it will write and waits for their answer. Ask with the host's structured-question tool, and in plain text when none is available.

## Steps

### 1. Prompt cache

Read `~/.claude/settings.json`. When `promptCacheTtl` is already `"1h"`, say so and go on to step 2.

Otherwise tell the user why, in these words or close to them: "An s-stack session often waits more than five minutes for a subagent or for you, and with a five-minute cache each of those waits rewrites the whole context to the cache. A one-hour cache costs more per write but avoids most of them, and in measured s-stack runs it cut the main sessions' cache-write cost by more than half. Unset, the setting is one hour only on a Claude subscription within its limits, and five minutes on an API key, Bedrock, Vertex or Foundry." Then ask whether to set `"promptCacheTtl": "1h"`. On yes, write that key into the file and keep every other key as it was. On no, leave the file alone.

Tell the user to leave `subagentPromptCacheTtl` unset, because subagents rarely sit idle for five minutes, so a one-hour cache only makes each of their writes cost more. When it is set to `"1h"`, ask whether to remove it, and remove it only on a yes.

### 2. Shell

In the same file, when `env.CLAUDE_CODE_SHELL` is already `"/bin/bash"`, say so and go on to step 3.

Otherwise tell the user why, in these words or close to them: "Agents write their commands for bash, but on macOS Claude Code runs them in zsh. There, an unquoted `--include=*.py` or a glob that matches nothing stops the command before it starts. This setting makes the Bash tool use bash in every Claude Code session, subagents included. Your terminal stays on zsh. Agents can no longer use the aliases and functions from your zsh profile." Name the current value if there is one. Then ask whether to set `CLAUDE_CODE_SHELL` to `"/bin/bash"` in the `env` block. On yes, write that key, creating `env` if it is missing, and keep every other key as it was. On no, leave the file alone.

### 3. Models

The rule is `~/.claude/rules/sstack-models.md`. Claude Code loads every file in `~/.claude/rules/` into each new session. Keep these lines out of `pstack-models.md`, because `/setup-pstack` drops role lines it does not know.

The rule has two kinds of line, and when it exists its values are the current choices:

- Subagent roles, `phase agent`, `pr creator` and `exploration`, which the agent that starts each one reads. Without the rule all three start at `claude-opus-5-6-medium`. A role the user wants left on its pstack-models line or default gets no line.
- Main sessions, `spec session`, `orchestrator session` and `planner session`, which `sam-mode/scripts/launch.sh` reads when it starts a session. Each value is a Claude Code model id with an optional `-low`, `-medium`, `-high`, `-xhigh` or `-max` effort suffix, such as `claude-fable-5-2-medium`; the launcher passes them to claude as `--model` and `--effort`. A role with no line starts on Claude Code's default model. Without the rule none has a line.

Show every role with its value and ask the user to accept them or name another model for any role.

Overwrite the whole file in this shape, keeping only the lines the user chose:

```markdown
# s-stack models

These lines override poteto-mode's defaults for the s-stack subagents they name, and set the model s-stack's launcher starts each named main session on. A subagent role with no line keeps its pstack-models line or default; a session with no line starts on Claude Code's default model.

- phase agent: claude-opus-5-6-medium (the subagent the orchestrator starts for each leg of a phase)
- pr creator: claude-opus-5-6-medium (the PR creator subagent a phase agent starts)
- exploration: claude-opus-5-6-medium (read-only subagents that map code, docs or transcripts for a spec writer, planner or phase agent)
- spec session: claude-opus-5-6-medium (the spec writer's main session)
- orchestrator session: claude-fable-5-2-medium (the orchestrator's main session)
- planner session: claude-opus-5-6-medium (the planner's main session)
```

The launcher takes the fourth space-separated word of a session line as its value, so keep `- <role> session: <value>` with the value straight after the colon.

### 4. Confirm

Tell the user what changed, and that the settings apply to sessions started from now on. A resumed session keeps the model of its last reply.
