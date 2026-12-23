---
description: Python style rules for agent-written code — keyword-only parameters, the project's identifier aliases, NamedTuple and enums for domain values, named exceptions, prompt text, async I/O, top-of-file imports and no unused export surfaces.
applyTo: "**/*.py"
---

# Python rules

Where a project's own convention differs, follow the project.

## Signatures

- Every function with more than one parameter starts with `*` (or `self, *`). A one-parameter function may end with `/`. Never write `/, *` in the middle of a list.
- A new parameter that every caller must decide gets no default.

## Types

- Type ids, paths, slugs and digests with the project's existing `NewType` or alias, in scripts and tests too. Define a new one only when none exists. Convert once, where the value is created.
- Model a date, range or count with a structured type, not a string or a bare `int` guarded by checks. Return a named result variant, not `None` or an error string, for a failure the caller handles.
- Use a `NamedTuple` for multiple return values, multi-field keys and paired lists. No anonymous tuples and no reading a tuple by index.
- No `Any`, `object` or untyped `dict` in a signature. Use enums for closed sets of values, and never repeat their values as string literals.
- Give tagged unions a discriminator, and `match` over them exhaustively, ending in `assert_never`. No `case _`.
- Pass `strict=True` to `zip` in production code.
- A type that is mostly behaviour is a plain class, not a dataclass.
- Fix a type error rather than ignoring it. Scope an unavoidable ignore to its error code.

## Errors

- Raise a named subclass of the project's domain error, not a built-in or a framework base such as `BadRequestException`. Add one when none fits. Re-raise with `from err`.
- Keep exception messages constant, so error grouping stays stable. Identifiers, paths and counts go in structured fields or logs.
- No `assert` outside tests.

## Async

- No synchronous I/O or CPU-heavy work inside `async def`. Use the async client or the project's worker-thread helper.
- Close or commit a database session before awaiting an external service.

## Prompt text

Write text a model reads as a triple-quoted string through `textwrap.dedent` or `inspect.cleandoc`, or as a module-level constant. Do not split it across adjacent literals or build a stable tool description by conditional concatenation.

## Modules

- Imports go at the top of the file. One inside a function needs a real import cycle or a measured cost, stated beside it.
- No `__all__` in a module nothing star-imports, and no package `__init__` re-export that nothing imports.
- Do not import underscore names across modules. Drop the underscore when you share a helper.
- No local aliases for classes. ORM aliasing calls are fine.
