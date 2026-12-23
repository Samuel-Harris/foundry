---
name: cursor-cost-review
description: Analyse an exported Cursor usage-events CSV together with local agent transcripts to find where Cursor spend goes and which changes would cut it without lowering engineering quality. Use when the user shares a Cursor usage or billing CSV, asks why their Cursor costs are high, or wants to reduce Cursor, model, token, Opus, Max or subagent spend.
---

# Cursor Cost Review

Explain where a period's Cursor spend went and rank the changes that would cut it without lowering engineering quality. Change nothing without explicit approval.

## Inputs

- The path to a Cursor usage-events CSV. If the user has not given one, ask for it and stop.
- Transcripts under `~/.cursor/projects/*/agent-transcripts/`.
- Whatever decides which model runs: user rules, `~/.cursor/rules/*.mdc`, `.cursor/rules/`, and the `model` fields of subagents (`.cursor/agents/`, `~/.cursor/agents/`) and of skills that spawn them.

Run both scripts, with paths relative to this skill's directory. The CSV has the dollars; only the transcripts show which chats, subagents and skills used the turns.

```bash
python3 scripts/summarise_usage_csv.py USAGE.csv --json /tmp/cursor-usage.json
python3 scripts/summarise_transcripts.py --csv USAGE.csv --json /tmp/cursor-transcripts.json
```

## Reading the figures

- Each CSV row is one billed request. Its token counts are cumulative over the request's turns, each of which re-sends the conversation.
- The cache and output split per model is a least-squares fit. `0%` means the fit could not separate that component, not that it was free.
- The **Max Mode** column is a large-context mode, distinct from a `-max` effort tier in the model slug.
- Rows with a free or `-` cost are excluded from the totals; they are not savings.
- Transcripts omit tool results, so measure by assistant turns, not characters. Turn share is not dollar share: main-chat turns carry far larger contexts than subagent turns, so a subagent bucket's turn share × the main-chat model's spend is an upper bound.
- `inherit` subagents run on the main chat's model.

## Ranking changes

- Give each change a saving in **$/week**, its quality risk, and a label: **measured** (read from the CSV), **estimated** (from a fit or a turn-share bound) or **guess**.
- Rank by saving × confidence. Recommend only changes worth at least **5% of the period's spend**. If there are none, say the configuration is already cost-optimised and show the evidence.
- Keep the strongest models on hard implementation, design and adversarial review. Move exploration, summarising, CI watching and write-ups down a tier. For the main chat, prefer a lower effort tier over another model family.

## Report

Build a Cursor Canvas, following the host's Canvas skill, or write a Markdown report next to the CSV if the host has none. Cover the total and where it went, spend by model and by day, the dominant model's cost split, spend by context bucket, main chats against each subagent bucket, the ranked changes, and the caveats, including unmatched subagents.

In chat, lead with the answer, link the report, and give the top three changes with $/week.

Then list each configuration edit (file, line, before and after), ask which to apply with the host's structured question tool, and apply only those. Shorter chats and not choosing Max are advice only.
