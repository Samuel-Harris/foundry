---
name: monorepo-init
description: Initialise or retrofit a monorepo for structured agentic development through an interactive design interview and a working scaffold with machine-enforced module boundaries, nested AGENTS.md files, pre-commit, CI gates, and CODEOWNERS. Use when starting or restructuring a repository, scaffolding a project, preparing a codebase for AI-agent development, adding module-boundary enforcement or AGENTS.md files, or fixing structural drift in agent-generated code. Supports Python with uv, Tach, and Import Linter; TypeScript with pnpm, Turborepo, and Nx or dependency-cruiser. Do not use for a narrow feature change that does not alter repository structure.
---

# Monorepo Init

Produce a repository whose structure a machine can verify. Back every structural rule with a check that fails in pre-commit and CI, and label any rule you cannot enforce as advisory.

## Gate

Write no scaffold file until the user explicitly confirms a Design Decision Record. Silence or ambiguity is not confirmation. If the user asks for sensible defaults, fill the record from the defaults and ask for one-line confirmation.

Infer what you can from the request and the repository, then interview in 3–6 questions, one axis (or two related ones) at a time, saying what each answer changes in the structure. The record covers: languages and runtimes, deployables, directory layout, dependency rules, boundary tooling, versioning and publishing, migrations, testing, task runner, CI, ownership, agent instructions, and what is out of scope.

## Structural defaults

- Deployables go under one top-level directory (`apps/`, or `services/` for many independent services) and shared code under another (`libs/` for Python, `packages/` for TypeScript). Data/ML repositories add `pipelines/`, `notebooks/`, `configs/` and a gitignored `data/`.
- Deployables import libraries and never each other. Libraries form layers, and a lower layer never imports a higher one. Services share only schemas, through `libs/contracts`.
- Application code never imports `infra/`, `notebooks/` or `data/`.
- CLIs are thin entry points over `libs/`.
- Each member has its own manifest, `src/` and `tests/`. Each service owns its migrations.
- Keep central registries (route tables, member lists) few, append-only and alphabetised, because parallel agents conflict on them.
- Default to a modular monolith. Extract a service only for scaling, ownership or compliance.
- Python: uv, Tach and Import Linter. TypeScript: pnpm, Turborepo and dependency-cruiser, or Nx from roughly ten projects or when affected execution or remote caching is needed.
- Recommend Pants, Bazel or Buck2 only with at least three languages, 100 targets and a dedicated build engineer. Never scaffold them.

Read [references/python-stack.md](references/python-stack.md) for Python members and [references/typescript-stack.md](references/typescript-stack.md) for TypeScript members.

## Scaffold

Besides the workspace configuration and the member packages, produce:

- a root `justfile` (a Makefile if the user prefers) with `fmt`, `test`, `lint`, `typecheck`, `boundaries` and `check`; add `makemigrations <service>` and `migrate <service>` where a service has a database;
- pre-commit with the fast checks, run as local hooks through the workspace environment so versions match the lockfile;
- CI that installs from the frozen lockfile and runs the boundary checks;
- CODEOWNERS with a catch-all first, then per-directory rules;
- `docs/STRUCTURE.md`: how to add or split a package, and how to change a dependency direction, which needs asking first;
- one sample library to copy, with 2–3 small domain-flavoured pure functions, tests, a public `api` module and enforced private internals. Add no other business logic;
- a root AGENTS.md and one per top-level package;
- a check, wired into `just check` or CI, that every top-level package has an AGENTS.md and every command AGENTS.md names exists in the task runner.

Pin tool versions. Run `git init` only when there is no repository, and commit only when the user asks.

### AGENTS.md

Write only what an agent cannot infer from the code: the repository map with its dependency rules, the commands, and boundaries split into Always, Ask first and Never. Ask first covers changing layers, adding a top-level directory and editing `infra/`; Never covers editing generated code. Point to `just check` instead of repeating its flags. Package files are 5–8 lines. Put host-specific rule files in only for what AGENTS.md cannot express.

Claude Code reads `CLAUDE.md`, not AGENTS.md: add a `CLAUDE.md` containing exactly `@AGENTS.md`. Cursor, Copilot and Codex read AGENTS.md natively; Codex silently truncates it at 32 KiB.

## Existing repositories

Confirm a record that also holds the target layout, the ratchet plan and the migration order. Then:

1. Map the current coupling and show it to the user. Start with the one or two boundaries whose violation does most harm.
2. Add CODEOWNERS.
3. Turn enforcement on now, with existing violations baselined so that only new ones fail and the count can only fall. Keep the baseline in a line-per-entry format that merges cleanly.
4. Move one module at a time, leaving the old code working, and delete its baseline entries as it lands.
5. Add AGENTS.md files last, once the commands and boundaries exist.

## Done when

- A clean install and `just check` pass (run `just fmt` first).
- Both illegal imports have been seen to fail, then been removed: an undeclared cross-package import, and a forbidden import that is declared in the importer's manifest. The sample library's private internals are also seen to be protected.
- In an existing repository, a violation outside the baseline fails, and so does a higher count.

In the handover, give the evidence for these and tell the user to make the CI job a required status check, and to require Code Owner review if there are several owners.
