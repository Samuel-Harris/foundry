---
description: "Persisted data, queued payloads, stored tool calls and wire contracts must stay readable across a deploy in both directions; everything else gets one canonical contract and no compatibility shims. Use when changing a stored shape, schema, enum, API response or payload, or when tempted to keep an old name, alias, re-export or second endpoint."
applyTo: "**/*"
---

# Compatibility surfaces

## Data that outlives the process

Persisted rows and JSON, pickled task payloads, queue messages, saved tool calls, and requests from a client bundle still open during a deploy must stay readable in both directions: the previous release reads the new shape, and the new release reads the old one. This is required; do not ask.

- Write a new enum value or column only in a release after the migration that adds it has shipped.
- Drop a table, column, field or endpoint only in a release after its last reader has gone.
- Give a newly required field on stored data a default or a backfill.

## Everything else

Keep one implementation and one contract, and update the callers in the same change. Do not add aliases, re-exports, old-name fallbacks, optional parameters for old callers, parallel schemas, second entry points or adapters. Leaving them out needs no approval.

If you think one is needed for anything other than the data above, ask the user before adding it: what stays supported, who depends on it and for how long.
