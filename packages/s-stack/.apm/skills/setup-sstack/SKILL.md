---
name: setup-sstack
description: Cut Claude Code spend for s-stack runs without lowering quality. Sets the main conversation's prompt cache to one hour, with the user's approval, and writes the sstack-models rule that puts s-stack's PR creator and exploration subagents on a cheaper model. Use for /setup-sstack, "configure s-stack models", or reducing s-stack's cost.
---

# Setup sstack

Apply two cost settings for s-stack in Claude Code, which s-stack requires. Each step shows the user what it will write and waits for their answer. Ask with the host's structured-question tool, and in plain text when none is available.

## Steps

### 1. Prompt cache

Read `~/.claude/settings.json`. When `promptCacheTtl` is already `"1h"`, say so and go on to step 2.

Otherwise tell the user why, in these words or close to them: "An s-stack session often waits more than five minutes for a subagent or for you, and with a five-minute cache each of those waits rewrites the whole context to the cache. A one-hour cache costs more per write but avoids most of them, and in measured s-stack runs it cut the main sessions' cache-write cost by more than half. Unset, the setting is one hour only on a Claude subscription within its limits, and five minutes on an API key, Bedrock, Vertex or Foundry." Then ask whether to set `"promptCacheTtl": "1h"`. On yes, write that key into the file and keep every other key as it was. On no, leave the file alone. Never change the key without the user's yes.

Tell the user to leave `subagentPromptCacheTtl` unset, because subagents rarely sit idle for five minutes, so a one-hour cache only makes each of their writes cost more. When it is set to `"1h"`, ask whether to remove it, and remove it only on a yes.

### 2. Models

The rule is `~/.claude/rules/sstack-models.md`. Claude Code loads every file in `~/.claude/rules/` into each new session. Keep these lines out of `pstack-models.md`, because `/setup-pstack` drops role lines it does not know.

When the rule exists, its role values are the current choices. Otherwise both roles start at `claude-sonnet-5-5-medium`, which costs half of Opus 5.5 on every token type and does work that is cheap to check. Show both roles with their values and ask the user to accept them or name another model for either role. A role the user wants left on its pstack-models line or default gets no line.

Overwrite the whole file in this shape, so re-runs stay idempotent:

```markdown
# s-stack models

These lines override poteto-mode's defaults for the s-stack subagents they name. A role with no line keeps its pstack-models line or default.

- pr creator: claude-sonnet-5-5-medium (the PR creator subagent a phase session starts)
- exploration: claude-sonnet-5-5-medium (read-only subagents that map code, docs or transcripts for a spec writer, planner or phase session)
```

### 3. Confirm

Tell the user what changed, and that both settings apply to sessions started from now on. Re-running this skill updates them.
