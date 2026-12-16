---
name: principle-encode-lessons-in-structure
description: "Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. Encode the rule as a lint, metadata flag, runtime check, or script instead of more text."
disable-model-invocation: true
---

# Encode Lessons in Structure

When a rule must hold across places (a list kept in step with another file, a step every caller must remember, a field added in several spots), make a test, a type or one source of truth enforce it. A comment asking people to keep things in step is not enforcement.

If the lesson needs judgement and cannot be encoded, make the instruction more prominent and add an example of the failure mode.

**Corollary:** If the fix is structural, only use the structural fix. The instruction is the symptom.
