# Python stack: uv, Tach and Import Linter

Tach's schema and package semantics change between versions. Check them against the installed one.

## uv

- Keep the root virtual (`[tool.uv] package = false`), with `[tool.uv.workspace] members` and the shared dev tools in the root `[dependency-groups]`. Per-member dev groups do not install automatically across members.
- A dependency between members needs both a `dependencies` entry and `[tool.uv.sources] <name> = { workspace = true }`.
- `uv sync --all-packages` installs everything. The workspace `requires-python` is the intersection of the members'.
- Use path or Git sources instead of a workspace when a member needs a conflicting dependency version.
- Give every member a unique import name that shadows nothing (`platformlib`, not `platform`), and set pytest's `--import-mode=importlib`, or same-named test files collide.
- Pyright and mypy need per-member runs or configured source roots.

## Tach: are imports declared?

When members have their own `pyproject.toml`, Tach treats them as separate packages. `[[modules]]`, `depends_on` and `layers` rules across members are then **silently inert**: do not write them. Use `tach check-external`, which needs only `source_roots`, and say in a comment in `tach.toml` that cross-package policy lives in Import Linter.

`check-external` fails on undeclared imports and on declared dependencies that are unused, so declare only what each member imports.

Use `[[modules]]`, `layers`, `[[interfaces]]` and `tach check` only inside one package or in a single-package repository.

## Import Linter: are imports allowed?

`check-external` passes a forbidden import once it is declared, so both gates are needed. Import Linter imports the packages, so install the workspace before `uv run lint-imports`.

```ini
[importlinter]
root_packages =
    payments
    orders
    contracts
    platformlib
include_external_packages = True

[importlinter:contract:package-layers]
name = Package layers: services independent above platform and contracts
type = layers
layers =
    payments | orders
    platformlib
    contracts

[importlinter:contract:contracts-public-interface]
name = contracts internals importable only within contracts (use contracts.api)
type = protected
protected_modules = contracts._schemas
allowed_importers = contracts
```

- `a | b` are independent siblings; `a : b` may import each other.
- Protect a public interface with `protected`, not `forbidden`: `forbidden` follows indirect chains, so it also fails callers that use only the public module.
- Use `forbidden` to quarantine `notebooks/` or to keep third-party packages out of a pure layer.

## Baselining an existing repository

- Tach: `# tach-ignore` on a line, or `deprecated = true` on a dependency edge.
- Import Linter: `ignore_imports`.

## Alembic

Each service with a database owns its `alembic/` directory, configuration and `version_table`, even when services share a database. Create `alembic.ini`, `env.py` and an empty `versions/` only for services that declared one, and add no ORM code nobody asked for.
