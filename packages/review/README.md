# review

Branch-level correctness, security and maintainability audits, plus a pull-request context page.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `pr-context` | Build a state-chart page (a Cursor canvas or a Claude Code artifact) of a pull request and the system around it, without reviewing the diff. |
| Skill | `thermo-nuclear-code-quality-review` | Run an extremely strict maintainability review for abstraction quality, the project's own rules, tests that cannot fail, giant files, and spaghetti-condition growth. |
| Skill | `thermo-nuclear-review` | Comprehensive security and correctness audit of a branch's changes. |
| Skill | `quick-review` | Launch both thermo-nuclear review subagents in parallel, then synthesise their findings. |
| Agent | `thermo-nuclear-code-quality-review-subagent` | Thermo-nuclear code quality audit (maintainability, structure, 1k-line rule, spaghetti, simpler structure). |
| Agent | `thermo-nuclear-review-subagent` | Thermo-nuclear branch audit (bugs, breaking changes, security, devex, feature-flag leaks) scoped to the diff. |

## Install

```bash
apm install Samuel-Harris/foundry/packages/review#^0.1.0 --target cursor,claude,copilot
```

## Targets

Deployed to `cursor`, `claude` and `copilot`.
