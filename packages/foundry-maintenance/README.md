# foundry-maintenance

Keep Foundry's own guidance current from recent PR reviews and agent transcripts, fit it to new models, and trial significant changes in live work.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `guidance-retro` | Mine PR review comments and local Claude Code and Cursor transcripts for defects and friction, agree every noticeable change to Foundry with the user, and open draft PRs. |

## Modes

- **Retro.** `/guidance-retro owner/name [...]` mines a window, 30 days by default. It publishes a reference page, interviews you on the changes you would notice, and opens two draft PRs: trusted changes, then agreed ones. A change large enough to be its own feature becomes a brief under `.foundry/briefs/`.
- **New model.** `/guidance-retro new model <id> [guidance URL or notes]` cuts what the model no longer needs from every package, proposes new model defaults and opens one draft PR.
- **Verdict.** `/guidance-retro verdict` compares a live trial with earlier transcripts and asks you what to keep.

Trial records live in `docs/trials/`. One batch runs at a time.

## Requirements

The skill runs only from a Foundry checkout, because it changes Foundry's source. It reads transcripts under `~/.claude/projects/` and `~/.cursor/projects/`, and PR comments through an authenticated `gh`. Its scripts need Python 3.10 or later and no third-party packages. Their tests run with `python3 -m unittest discover -s packages/foundry-maintenance/tests`.

## Install

```bash
apm install Samuel-Harris/foundry/packages/foundry-maintenance#^0.1.0 --target cursor,claude,copilot
```

## Targets

Deployed to `cursor`, `claude` and `copilot`.
