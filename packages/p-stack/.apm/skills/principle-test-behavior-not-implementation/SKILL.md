---
name: principle-test-behavior-not-implementation
description: "Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails when that behaviour breaks and keeps passing when only the internals change."
disable-model-invocation: true
---

# Test Behaviour, Not Implementation

A test is a claim about what users of the code can observe through its interface: return values, errors, state they can read back, and effects on outside systems. Private helpers, internal call order, and intermediate data are implementation.

Judge each test against two edits, and make the first one for real:

- **Break the behaviour** (a wrong value, a skipped or doubled effect). If the test still passes, it proves nothing. The usual causes are a loose assertion, an expected value computed by the code under test, and an assertion on data the test built itself.
- **Change the internals** and keep every observable result. If the test fails, it is pinned to the implementation.

Before you commit a new test, make the first edit: revert the fix or break the line it covers, run the test, and see it fail. A test you have not seen fail proves nothing.

Keep a test that catches the first edit and survives the second. Rewrite or delete the rest. Drive the code through its public interface with a concrete input, and derive the expected value from the requirement. What an external service receives is behaviour. A call to an internal helper is not. Pair "this never happens" with a case where it does happen. Assert the error type that callers branch on, not the message. Replace a dependency by passing a fake in through a constructor or parameter, or use the real database the repository's fixtures provide. Do not patch module paths, private methods or global clients, and do not assert how many times your own code was called.
