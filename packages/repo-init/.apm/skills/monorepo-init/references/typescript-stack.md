# TypeScript stack: pnpm, Turborepo, and dependency-cruiser or Nx

## Turborepo and packages

- `turbo.json` uses the `tasks` key; `pipeline` is deprecated.
- For affected-only CI, use `turbo run test --filter='...[origin/main]'`, which needs Git history.
- Internal packages default to just-in-time: export `.ts` through `exports` with no build step. These cannot use `compilerOptions.paths`; use `exports` subpaths. Compile to `dist` when the output must be cached, and build and version only what is published to npm.
- `exports` maps are the only legal entry points. Avoid barrel files.
- Use project `references` with `"composite": true` for incremental type checks.

## dependency-cruiser

Start from `npx depcruise --init` and add named, `error`-severity `forbidden` rules. Paths are regular expressions, not globs, and `$1` refers back to a group in `from`:

```js
{
  name: "apps-not-to-apps",
  severity: "error",
  from: { path: "^apps/([^/]+)/" },
  to: { path: "^apps/", pathNot: "^apps/$1/" },
}
```

Also forbid cycles and imports from `packages/` to `apps/`. Its missing-deps rule catches undeclared imports.

## Nx

Tag every project on two dimensions, `scope:*` (domain) and `type:*` (app, feature, ui, util), and constrain both with `depConstraints` in `@nx/enforce-module-boundaries`. A scope may depend on itself and `scope:shared`; types depend only downwards. An untagged project can depend on nothing.
