---
description: Use when creating or refining implementation plans, especially handoff-ready plans another agent will execute.
applyTo: "**/*"
---

# Plan Handoff Standard

A different agent will execute the plan, with nothing but the plan and the repository. It should make only local coding judgements, never product, API, migration, rollout or architectural decisions.

- Settle every fact you can look up before you present the plan. Ask the user about each design choice that is theirs, and use the `deep-interview` skill when the intended behaviour or success criteria are ambiguous. Record a question the user chooses to leave open, with the consequences of each option.

## Every Plan Must Include

- The problem being solved and why it matters.
- The intended behaviour after the change, including user-visible behaviour, system behaviour, edge cases, and failure handling where relevant.
- Non-goals, constraints, compatibility expectations, migration expectations, rollout assumptions, and any other boundaries that affect implementation.
- The intended design: key models, contracts, data flow, state transitions, invariants, and why this design was chosen.
- The blast radius: known callers, affected files, schemas, APIs, database objects, generated artefacts, and tests.
- A concrete execution order that another agent can follow directly.
- Verification: tests, manual checks, downgrade or rollback checks where relevant, and the exact evidence that will prove the work is correct.
- A `quick-review` pass over the written code, then a refactor from that review: on a stacked PR, one review per layer of that layer's own diff, before the next layer is started; on a single PR, one review of the whole diff at the end. Do not collapse per-layer reviews into a review of the finished stack.

## Required Level Of Detail

- Include exact names when they matter: fields, routes, enums, tables, config keys, validation rules, mapping tables, and compatibility rules.
- Include code snippets for parts where precise structure matters.
- Include mermaid diagrams when they materially clarify architecture, data flow, migrations, ownership, or state changes.
- When a feature has multiple plausible implementations, document the rejected alternatives briefly and state why the chosen design was selected.
- State exact preconditions and postconditions for any exceptional path, override, migration, replay path, or operator-only workflow.
- Define what must remain unchanged as clearly as what must change.
