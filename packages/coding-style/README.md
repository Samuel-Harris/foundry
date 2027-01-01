# coding-style

Core engineering rules, compatibility guardrails, Python style, shell-command and agent-context guidance for agent-written code.

## What it installs

| Primitive   | Name                         | Purpose                                                                                                                                 |
| ----------- | ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Instruction | `agent-context`              | Keep agent instruction files progressively disclosed, applied to `**/*.md` — orientation and routing up top, detail in the file that owns it. |
| Instruction | `compatibility-surface-gate` | Keep persisted data and wire contracts readable across a deploy; give everything else one canonical contract and no compatibility shims. |
| Instruction | `python-rules`               | Python style rules, applied to `**/*.py` — keyword-only parameters, the project's identifier aliases, `NamedTuple` and enums for domain values, named exceptions, prompt text, async I/O, top-of-file imports and no unused export surfaces. |
| Instruction | `shell-commands`             | How to write commands for the agent's own shell tool on macOS, where the shell is zsh or bash 3.2 and the tools are BSD. |
| Instruction | `software-engineering-rules` | Core engineering rules for agent-written code — project rules, simplicity, scope, comments, tests, dependencies, reporting, and pull request scope and size. |

## Install

```bash
apm install Samuel-Harris/foundry/packages/coding-style#v0.1.0 --target cursor,claude,copilot
```

## Targets

Deployed to `cursor`, `claude` and `copilot`.
