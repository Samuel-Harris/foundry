# audit-repo

Theo's Codebase Speed Playbook as a six-phase repository audit that reports ranked wins and builds the ones you agree.

The phases come from [@theo](https://x.com/theo)'s thread of 24 December 2026. The source's steps for keeping agent history, the hidden 10x win hunt, history into evals, and PR and issue clean-up are left out, and where the source opens a PR for every win, this package reports first and builds only what you agree.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `audit-repo` | List the six phases, ask which to run, report ranked findings, and build the agreed ones as draft PRs. |

## Phases

| # | Phase |
| --- | --- |
| 1 | Compute bottlenecks |
| 2 | Slow tool calls |
| 3 | Slop audit |
| 4 | Cost and wait time |
| 5 | Useless test purge |
| 6 | Faster CI |

The history phases read Claude Code and Cursor transcripts on the machine the skill runs on.

## Install

```bash
apm install Samuel-Harris/foundry/packages/audit-repo#^0.1.0 --target cursor,claude,copilot
```

## Targets

Deployed to `cursor`, `claude` and `copilot`. The skill is written for Cursor and Claude Code.
