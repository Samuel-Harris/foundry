# theo-3g-repo-audit

Theo's Codebase Speed Playbook as a nine-phase repository audit that reports ranked wins and builds the ones you agree.

The phases come from [@theo](https://x.com/theo)'s thread of 24 December 2026. The source's PR and issue clean-up step is left out, and where the source opens a PR for every win, this package reports first and builds only what you agree.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `audit-repo` | List the nine phases, ask which to run, report ranked findings, and build the agreed ones as draft PRs. |

## Phases

| # | Phase |
| --- | --- |
| 1 | Keep agent history for at least six months |
| 2 | Compute bottlenecks |
| 3 | Slow tool calls |
| 4 | Hidden 10x win hunt |
| 5 | History into evals |
| 6 | Slop audit |
| 7 | Cost and wait time |
| 8 | Useless test purge |
| 9 | Faster CI |

The history phases read Claude Code and Cursor transcripts on the machine the skill runs on.

## Install

```bash
apm install Samuel-Harris/foundry/packages/theo-3g-repo-audit#^0.1.0 --target cursor,claude,copilot
```

## Targets

Deployed to `cursor`, `claude` and `copilot`. The skill is written for Cursor and Claude Code.
