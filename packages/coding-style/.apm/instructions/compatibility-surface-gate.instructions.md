---
description: "Persisted data, queued payloads, stored tool calls and wire contracts must stay readable across a deploy in both directions; everything else gets one canonical contract and no compatibility shims. Use when changing a stored shape, schema, enum, API response or payload, or when tempted to keep an old name, alias, re-export or second endpoint."
applyTo: "**/*"
---

# Compatibility surfaces

## Data that outlives the process is an obligation

Persisted rows and JSON, pickled task payloads, queue messages, saved tool calls, and requests from a client bundle still open during a deploy are read by code you cannot update in the same change. Before changing or removing such a shape, field, discriminator value or pickled symbol, check that the previous release can still read the new shape and the new release can still read the old one. That compatibility is required; do not ask. In-process callers, data that is always re-parsed, and constructors for data never persisted are not obligations: change them and update the callers.

Release order follows from this. Write a new enum value or column only in a release after the migration that adds it has shipped. Drop a table, column, field or endpoint only in a release after the last reader has stopped using it. Give a newly required field on stored data a default or a backfill.

## When this rule applies (engage deliberately)

Treat this as relevant when you are about to introduce **any** of the following:

- A **second** public or semi-public entry point for the same behavior (duplicate CLIs, workflow scripts, factories, or prompt builders).
- **Optional parameters** or branches whose only purpose is “keep old callers working” without an explicit product decision.
- **Parallel schemas** or serialization aliases for the same concept (e.g. extra `Literal` values, `AliasChoices`, or “v1 / v2” shapes) not mandated by an external consumer.
- **Adapters or wrappers** whose role is only to preserve an old type or file layout next to a new canonical one.

If you are only **deduplicating** logic inside the canonical path (private helpers, shared validation), this rule does **not** require a compatibility decision.

## Default

Prefer **one canonical implementation** and **one contract**. Do **not** add a compatibility surface unless it is **clearly required** (e.g. published API you cannot change, external system, or phased migration the user has committed to).

You do **not** need to ask the user before **choosing not to add** compatibility. Omitting a compat path is the default.

Before handing off, search your diff for aliases, re-exports, old-name fallbacks, schema version bumps, second endpoints and schemas duplicated in another format. Delete each one that no persisted data or deployed client needs.

## Before adding a compatibility surface

1. **Verify necessity** — not convenience, imagined callers, or fear of churn. Compat is for obligations you cannot move in the same change.

2. If there is **any** doubt, **ask the user** whether they want that surface **before** implementing it. Be specific: what stays supported, who depends on it, and for how long.

## Why this matters

Unnecessary compatibility surfaces tend to become **dead code**, **confuse readers** (two behaviors, unclear source of truth), impose **ongoing constraints** on refactors and tests, and **drift** from the canonical path because they are exercised and reviewed less often.

## Tests and tooling

Test doubles, fixtures, and narrow shims used **only** inside `tests/` to set up state are not “compatibility surfaces” in the sense above. Do not use this rule to forbid ordinary test helpers.
