---
name: optimise-agent-config
description: Audit a repository's agent configuration for the active targets (Cursor, Claude Code, GitHub Copilot) or evaluate whether a specific artefact (instruction, skill, subagent) is correctly placed. Use when optimising a repo for agentic development, improving indexing, adding or assessing instructions and skills, or deciding where information should live.
---

# Agent Config Optimisation

Audit the repository's agent configuration and report prioritised recommendations. **Change nothing until the user has chosen which recommendations to implement.** To place or assess a single artefact, use only the placement and validation sections.

Host formats change quickly, so check the current documentation of each active target before recommending a change. Where APM deploys the primitives, the documentation for the installed APM version is the authority. Create and update AGENTS.md files with the **agents-md** skill.

## Where information should live

Prefer `AGENTS.md`: it is portable across agents, and host-specific instructions are not.

| Content | Home |
| --- | --- |
| Needed on every request | Root `AGENTS.md`; an always-applied instruction only when it does not fit |
| Guidance for a directory | That directory's `AGENTS.md` |
| Guidance for a precise file pattern (`**/*.test.ts`, `**/migrations/*.py`) | Glob-scoped instruction |
| A multi-step procedure or domain expertise | Skill, with heavy material in `references/` |
| A prompt or command the user triggers | Skill with `disable-model-invocation: true`, and the manual trigger stated in `description` for hosts that ignore the key |
| Work that needs its own context window | Subagent |

An instruction scoped to most files in a directory (`backend/**/*.py`) belongs in that directory's `AGENTS.md`. Move its content there, or delete it if the content is already there.

On Cursor, a rule with a description, no `globs` and no `alwaysApply: true` loads on the agent's judgement; make it a skill if it is a procedure. Cursor's `/migrate-to-skills` does this.

## Size limits

| Context | Lines |
| --- | --- |
| Root `AGENTS.md` | ~100 |
| All always-applied instructions | ~200 |
| Total always-on context | <300 |
| One glob-scoped instruction | ~200 |
| `SKILL.md` body | ~500 |

## What to audit

- Placement, duplication, staleness and size of every `AGENTS.md`, instruction, skill (with its subdirectories) and subagent, including legacy host commands.
- Indexing: large reference docs, data, generated code, binaries and vendored code. On Cursor, `.cursorignore` hides files from the agent, while `.cursorindexingignore` only removes them from the semantic index. Deployed agent-config directories (`.cursor/`, `.claude/`, `.github/agents/`, `.agents/`) belong in the second.
- Hooks, MCP servers for services the project uses, sandbox settings, and drift between declared and deployed packages.
- Host files: hooks in `.cursor/hooks.json`, `.claude/settings.json` and `.github/hooks/*.json`; MCP servers in `.cursor/mcp.json` and `.mcp.json` (Claude Code and Copilot); legacy commands in `.cursor/commands/`, `.claude/commands/` and `.github/prompts/`.

APM sources deploy as follows:

| Source | Cursor | Claude Code | GitHub Copilot |
| --- | --- | --- | --- |
| `.apm/skills/<name>/SKILL.md` | `.agents/skills/` | `.claude/skills/` | `.agents/skills/` |
| `.apm/agents/<name>.agent.md` | `.cursor/agents/` | `.claude/agents/` | `.github/agents/` |
| `.apm/instructions/<name>.instructions.md` | `.cursor/rules/` | `.claude/rules/` | `.github/instructions/` |
| Instruction scope key `applyTo` | `globs` | `paths` | `applyTo` |

## Artefact validation

Run this skill's `scripts/validate-artefacts.sh [repository-root]`. It checks the required frontmatter of skills, agents and instructions, in both the APM sources and the deployed copies.

An agent's `readonly` key is enforced only on Cursor, so state read-only intent in the agent body too.

## Report

Number every recommendation and group them as P0 (critical, low effort), P1 (important), P2 (recommended) and P3 (nice to have). Give each the change, the reason and the exact file contents. List separately any UI-only settings the user must check, such as Cursor's codebase indexing. Then ask which to implement, by number, by priority or all, and wait for the answer.

When you move or trim guidance, it must still load for every file it governs. A rule under `a/` does not load for `b/`, and a pointer that only says "read X" does not keep a rule loaded.
