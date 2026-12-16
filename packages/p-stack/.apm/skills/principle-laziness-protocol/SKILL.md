---
name: principle-laziness-protocol
description: "Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias towards deletion and the smallest change that solves the problem."
disable-model-invocation: true
---

# Laziness Protocol

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and let each reader derive from it. Handle one caller's special case in that caller, not with a flag threaded through shared code or a branch in a shared hook.
- **Minimise the diff.** Make the smallest change that solves the problem. Fewer lines beat "elegant" boilerplate. Every function, field, column, key, prop and output the diff adds has a caller in the diff. Delete the rest before review.
