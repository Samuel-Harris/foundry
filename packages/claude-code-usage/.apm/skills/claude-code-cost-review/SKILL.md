---
name: claude-code-cost-review
description: Analyse local Claude Code session files to find where Claude Code spend goes and which changes would cut it without lowering engineering quality. Use when the user asks why their Claude Code costs or usage are high, wants a spend breakdown by model, effort, subagent or skill, or wants to reduce Claude Code, Opus, token, cache or subagent spend.
---

# Claude Code Cost Review

Explain where a period's Claude Code spend went and rank the changes that would cut it without lowering engineering quality.

## Data

```bash
python3 scripts/summarise_sessions.py [--since YYYY-MM-DD] [--until YYYY-MM-DD] --json <scratch file>
```

The path is relative to this skill's directory. The script reads `~/.claude/projects/`, both dates are inclusive, and the default window is the seven UTC days ending today. It prints aggregates and subagent descriptions, never transcript content.

- A model with `fitted: false` in `rates_per_million_tokens` is priced from standard ratios, so its cost split is an estimate.
- In `reconciliation`, the gap between `cost_state_total` and `priced_requests_total` is spend Claude Code recorded but no transcript request holds. It cannot be dated, so it is outside every window.
- `(inherited)` buckets in `by_agent` are subagents with no explicit model, which run on the main chat's model.
- Projects are named after working directories, so worktrees of one repository appear separately.

Compare the spend with the configured routing: models and effort in user and project settings, subagent definitions, skills that spawn subagents, and the rules in `CLAUDE.md`, `~/.claude/rules/` and `.claude/rules/`.

## Recommendations

- Give each saving in $/week, labelled **measured** (read from script output), **estimated** (derived from a share or a bound) or **guess**, with its quality risk.
- Keep the strongest models on hard implementation, design and adversarial review. Move exploration, summarising, CI watching and write-ups to cheaper ones.
- Rank by saving × confidence. Recommend only levers worth at least 5% of the period's spend. If there are none, say the configuration is already cost-efficient.

## Report

Publish a private Artifact, or write `claude-code-cost-review-<end date>.md` in the current directory when the Artifact tool is unavailable. Cover the total and $/week, spend by model and day, the dominant model's cost split, spend by context size, the main chat against each subagent bucket, the costliest skills, the ranked levers and the caveats.

In chat, lead with where the money went, link the report and give the top three levers.

Then list each configuration edit (file, before and after) and ask which to apply. Edit nothing before approval. Apply only the approved edits, then show the resulting diff.
