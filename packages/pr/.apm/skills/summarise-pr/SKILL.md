---
name: summarise-pr
description: Summarise provided PR change context into concise PR-description bullets. Use when the user asks for a PR description summary, major changes, or design decisions, or invokes this skill after another skill or command has supplied the change context.
disable-model-invocation: true
---

# Summarise PR

Turn change context that is already in the conversation (a diff, changed-file summary, commit list or
implementation plan) into a pull-request description. Do not gather context yourself; if there is
none, ask for it.

```markdown
## Summary

- <1–3 bullets: what changed and why it matters, and what will behave differently for users or in production once this merges, including any infrastructure resources created, replaced or destroyed>

## Changes

- <grouped, concise bullets of the major changes>

## Design decisions

- <notable decisions and rejected alternatives, only where they matter>

## Test plan

- [ ] <how the change was verified>
```

- Follow the repository's existing PR style when one is available.
- Lead with the outcome and why, and group by logical change, not by file.
- Give every behaviour change in the diff a bullet, however small.
- Omit a section that has nothing meaningful to say.
- State only what the supplied context supports. If it is partial, say which parts the description was
  written from.
