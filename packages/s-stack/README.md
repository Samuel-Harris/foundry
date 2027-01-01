# s-stack

Run one large feature as cooperating Claude Code agents: sessions in tmux panes that plan and coordinate, and a subagent for each phase in its own worktree.

[GUIDE.md](GUIDE.md) explains how s-stack works and how to run a feature, with diagrams of the roles, the phase states and the messages.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `sam-mode` | Run one large feature as cooperating Claude Code agents, with each phase in its own worktree. |
| Skill | `setup-sstack` | Set the prompt cache that cuts s-stack's Claude Code spend, bash as the shell for agents' commands, the subagent models, and the model each main session starts on. Run it once after installing. |

## Depends on

- `p-stack`
- `deep-interview`
- `review`
- `pr`
- `planning`
- `coding-style`

## Install

```bash
apm install Samuel-Harris/foundry/packages/s-stack#^0.1.0 --target cursor,claude,copilot
```

## Requirements

- Claude Code 2.1.224 or later, with cross-session messaging. The phase agents need subagents that can start subagents, proven on 2.1.358.
- tmux.
- workmux.
- For AFK mode, macOS for keeping the machine awake and for the watchdog that restarts the orchestrator, which the developer installs once with `scripts/afk-watchdog.sh install`. On other systems AFK mode runs without both. The launcher loads the skill's usage mod into the orchestrator's session, so it can read the plan's usage limits. That needs a Claude Code build with mod support, proven on 2.1.330.

## Targets

Deployed to `cursor`, `claude` and `copilot`, like every Foundry package. Only Claude Code can run the workflow, because it needs cross-session messaging.
