---
name: principle-migrate-callers-then-delete-legacy-apis
description: "Apply when introducing a new internal API while old callers still exist. Migrate callers and delete the old API in the same wave instead of preserving compatibility layers."
disable-model-invocation: true
---

# Migrate Callers Then Delete Legacy APIs

Before deleting the old API, search for every caller by name and as a string, in config, templates, other languages and test fixtures. Migrate each in the same change. Stored rows and queued messages that hold the old value are callers too, so migrate them or keep reading them until a migration has. A route you deprecate instead of delete names its removal ticket in the PR.

- Update tests to assert the new contract, and delete tests that only protect pre-refactor implementation details

**When this applies:**

- No external users depend on backward compatibility
- The project can absorb coordinated breaking changes
- The new API is part of a simplification or refactor initiative
