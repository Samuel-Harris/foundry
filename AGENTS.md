# Working in this repository

Operational notes for agents editing Foundry. This repository publishes twenty-two
[APM](https://microsoft.github.io/apm/) packages — twenty-one content packages plus
a meta-package. Almost everything surprising about it comes from the pinned CLI,
so this file records **empirically verified APM 0.32.0 behaviour**, not a
restatement of the design. For what each package contains, see `README.md`; for
the dependency graph and the CLI defects it works around, see
`docs/DEPENDENCY-CONTRACTS.md`.

## Caveat: this describes apm-cli 0.32.0

The repository pins **apm-cli 0.32.0**. APM is **pre-1.0** (0.32.0 < 1.0.0), so
CLI flags, manifest keys, supported targets, deploy paths and bundle formats are
all subject to change without notice.

Do not cite a commit for the pin. `apm --version` prints a trailing short SHA,
but the published wheel ships with `__BUILD_SHA__ = None` and falls back to
`git rev-parse --short HEAD` resolved from the site-packages directory, so the
SHA it prints is the **consuming repository's** HEAD, not the CLI's. It changes
on every commit here and identifies nothing about the installed CLI.

Every statement below was observed with 0.32.0 on macOS. **Re-verify against the
installed version before relying on it.** The pinned version is repeated in the
`README.md` prerequisites, in `.github/workflows/ci.yml` (`apm-version`) and in
`.githooks/pre-commit`; the four must stay in step. If you bump one, bump all
four and re-run `bash tests/structural/run-tier1.sh`.

## Which CLI runs

- Repository scripts default to the local virtual-environment copy when it
  exists and fall back to a `PATH`-resolved `apm`. `.venv-apm/` is gitignored,
  so a fresh clone has only the `PATH` copy.
- A bare `apm` resolves through `PATH`. On the authoring machine that is
  Homebrew's `/opt/homebrew/bin/apm`, which can drift from the pin.
- **Prefer the venv copy** so a Homebrew upgrade cannot silently change
  behaviour. Confirm with `apm --version` before trusting a result. The
  pre-commit hook refuses to run when that version is not 0.32.0.
- `.venv-apm/` and `apm_modules/` are gitignored. Never commit them.

## Bound every `apm` call

Wrap `apm` in a hard timeout, always:

```bash
timeout 300 apm pack --dry-run --verbose          # Linux / CI
perl -e 'alarm shift; exec @ARGV' 300 apm pack --dry-run --verbose   # macOS, no GNU timeout
```

`apm` 0.32.0 serialises every state mutation behind one OS-user lock,
`~/.apm/.apm-lifecycle.lock`, with a 120-second bounded wait
(`LIFECYCLE_LOCK_TIMEOUT = 120.0`). `apm install`, `apm lock`, `apm update`,
`apm compile`, `apm init`, `apm prune`, `apm deps` and `apm audit --strip` take it, as does every other
state-mutating command (`apm uninstall`, `apm config`, `apm approve`,
`apm marketplace`, `apm plugin`, `apm lifecycle`). Commands that mutate state
skip the lock under `--dry-run`. A concurrent or orphaned APM process makes the
next command print
`Another APM operation is running; waiting up to 120s.` and block for up to two
minutes before raising `LifecycleBusyError`. That, not network resolution, is
what makes an unbounded `apm` call look like a hang. `apm pack` does **not**
take the lock and fails fast, but bound it anyway.

`tests/structural/run-tier1.sh` implements a `bounded` helper that prefers
`timeout`, then `gtimeout`, then `perl -e 'alarm shift; exec @ARGV'`. Reuse it
rather than calling `apm` directly.

## Manifest schema

Each package has `packages/<name>/apm.yml`:

```yaml
name: planning
version: "0.1.0"
description: "Socratic requirement gathering, plan authoring and plan review."
author: sam
license: MIT
repository: https://github.com/Samuel-Harris/foundry
targets:
  - cursor
  - claude
  - copilot
includes: auto
dependencies:
  apm:
    - path: ../deep-interview
    - path: ../review
scripts:
  check: apm audit --ci
```

Rules that bite:

- Use the plural `targets:` key. Never declare both `target:` and `targets:`.
- **Quote `version`.** YAML parses `0.1.0` as the string `0.1.0`, but a
  two-component version such as `1.10` parses as the float `1.1` and loses
  information. Quote it so the declared version is always the literal string.
- **Quote any `description` containing a colon.** An unquoted `:` followed by a
  space makes the whole manifest unparseable and every command fails with
  `mapping values are not allowed here`. The generator writes descriptions with
  `json.dumps`, which is always valid YAML.
- **Declare `dependencies: {}` explicitly, even when empty.** `apm pack` uses
  the presence of the `dependencies` mapping to decide whether to emit a bundle
  at all. Omitting it produces no bundle.
- Keep `scripts.check` as `apm audit --ci`, not `apm compile --validate`:
  `compile --validate` is a weak check that fails outright on a clean skill-only
  package (see below).
- The only targets used here are `cursor`, `claude` and `copilot`. They are
  always passed explicitly with `--target`; filesystem auto-detection is never
  relied upon.

## Dependencies: sibling paths, and why packing fails

Packages depend on each other through a **sibling relative path**:

```yaml
dependencies:
  apm:
    - path: ../planning
```

- This form **works for `apm install`**, `apm install --frozen` and
  `apm audit --ci`. The lockfile records it as `repo_url: _local/planning`,
  `source: local`, `local_path: ../planning`.
- This form **fails for `apm pack`**, in every format:

  ```text
  Error: Cannot pack — apm.yml contains local path dependency: ../planning
  Local dependencies are for development only. Replace them with remote references (e.g., 'owner/repo') before packing.
  ```

  The six packages that declare one — `default-stack`, `execution`,
  `planning`, `repo-init`, `s-stack` and `skill-creation` — are
  therefore **pack-blocked** from their committed manifests. The local Tier 1
  suite asserts that guardrail instead of skipping those packages silently.
- **Keep the `path:` form permanently.** A remote install rewrites each
  `path: ../<name>` to `packages/<name>` in the same repository at the same
  commit, so `apm install Samuel-Harris/foundry/packages/<name>#<ref>` gives a
  consumer mutually consistent siblings from one tag or branch. Verified with
  `swarm#main`, before that package and `explore` were removed: `architect`
  and `explore` resolved at the same commit, and the consumer lockfile records no local path. The remote form
  `{git: Samuel-Harris/foundry, path: packages/<name>, ref: "^0.1.0"}` would pin
  siblings to a tag, so a change spanning packages could not be tested on a
  branch. If bundles are needed,
  a release job rewrites a throwaway copy of each manifest to the remote form at
  the release tag and packs that.
- **Testing a feature branch.** Run `bash tests/structural/run-tier1.sh`
  against the working tree, then push and install
  `Samuel-Harris/foundry/packages/<name>#<branch>` in an empty directory.
- **A transitive sibling dependency is written with an absolute path.** Direct
  dependencies get a portable `local_path: ../<name>`, but a local dependency
  reached through another local package (for example `deep-interview` via `s-stack` in `default-stack`) also
  gets `anchored_local_path`, and its deployment owners are recorded as
  `local:<path>`. APM only relativises paths inside the project root
  (`packages/<name>`), and siblings are outside it, so every install writes
  `/absolute/path/to/packages/<name>`. The committed form is relative
  (`../<name>`): run `python3 scripts/relativise_lockfiles.py
  packages/<name>/apm.lock.yaml` straight after any `apm install`. It also
  rewrites the content hashes of files whose links name the sibling's hashed
  `apm_modules/_local/<hash>/` directory, so it reads the deployed files and
  exits `1` when one is missing or edited; reinstall, then rerun it. The
  pre-commit hook and Tier 1 run it before diffing. `anchored_local_path` and
  the `local:` owners must stay relative together;
  `apm audit --ci` rejects a relative owner whose `anchored_local_path` is
  absolute.
- **Only the direct-dependency form dedupes.** When a package is reachable both
  directly and transitively it appears twice in the lockfile. That is harmless
  unless the duplicated package is itself the parent of a third, which breaks
  `apm audit --ci` — see below.

## Root development manifest

The repository root has its own `apm.yml`, named `foundry`, so that one
`apm install --target cursor,claude,copilot` at the root deploys every
package's skills, agents and instructions into this checkout. It is for
working on Foundry with Foundry; consumers keep installing individual packages.

- It lists only **top-level** packages: those no other package depends on.
  Everything else is reached transitively. Listing a package that is also
  reachable through another listed one records it twice in the root lockfile,
  and `apm audit --ci` then fails with `ambiguous resolved_by parent` (see
  [Validate, audit and pack](#validate-audit-and-pack)). Listing every package
  directly reproduced exactly that failure for `deep-interview`.
- `default-stack` is not listed. It ships no primitives of its own, and its
  eleven dependencies would duplicate siblings the root already reaches.
- `tests/structural/check_root_manifest.py` enforces both rules: every package
  that ships anything under `.apm/` must be reachable, and no listed package may
  be reachable through another. It runs in the pre-commit hook and Tier 1. Add
  a new package to the root manifest when nothing else depends on it, and
  remove a listed package when another package starts depending on it.
- The root `apm.lock.yaml` is **gitignored**. It records every package's
  version and deployed-file hashes, so it would go stale on any package change.
  The per-package lockfiles stay the committed contract.
- Deploy output from an earlier install with a different dependency set is not
  pruned, and `apm audit --ci` reports it as unrecorded drift. Delete
  `.claude/`, `.agents/`, `.cursor/rules/`, `.cursor/agents/`,
  `.github/agents/`, `.github/instructions/` and `apm.lock.yaml` at the root,
  then reinstall.

## Primitive naming contracts

| Primitive   | Source path                                | Required frontmatter                                                        |
| ----------- | ------------------------------------------ | --------------------------------------------------------------------------- |
| Skill       | `.apm/skills/<name>/SKILL.md`              | `name`, `description`                                                       |
| Agent       | `.apm/agents/<name>.agent.md`              | `description` (plus optional `name`, `model`, `tools`, `color`, `handoffs`) |
| Instruction | `.apm/instructions/<name>.instructions.md` | `description`, `applyTo`                                                    |

- **Skill `name` must equal its directory name**, use lowercase letters, digits
  and single hyphens, and be at most 64 characters. `description` is at most
  1024 characters.
- Agents are `*.agent.md`, not `*.md`. Instructions are `*.instructions.md`, not
  `*.mdc`. Those suffixes are the source contract; the deployed suffix differs
  per target (see below).
- **APM 0.32.0 does not validate any of this.** `apm compile --validate` passes
  an agent with no `description`, and `apm pack` bundles a `SKILL.md` with
  invalid YAML. `tests/structural/validate_primitives.py` is the real gate: it
  checks required fields, the name/directory rule, valid YAML, the description
  length limit and that every relative link resolves on disk. Run it after any
  primitive edit.

## Instruction scoping translation

`applyTo` is translated per target by a **source** install:

| Target  | Deployed path                                 | Key emitted                                           |
| ------- | --------------------------------------------- | ----------------------------------------------------- |
| cursor  | `.cursor/rules/<name>.mdc`                    | `globs: "<pattern>"` (keeps `description`)            |
| claude  | `.claude/rules/<name>.md`                     | `paths:` as a YAML list (drops `description`)         |
| copilot | `.github/instructions/<name>.instructions.md` | `applyTo: "<pattern>"` verbatim (keeps `description`) |

A **plugin-format archive** install does not apply this translation: all three
targets then keep the source `applyTo` key, so Cursor gets no `globs` and Claude
gets no `paths`. Assert scoping from source installs only.

## Deploy locations

Observed from scratch consumers and the lockfiles. Paths are relative to the
**consumer** root.

| Primitive   | cursor                     | claude                     | copilot                                       |
| ----------- | -------------------------- | -------------------------- | --------------------------------------------- |
| Skill       | `.agents/skills/<name>/`   | `.claude/skills/<name>/`   | `.agents/skills/<name>/`                      |
| Agent       | `.cursor/agents/<name>.md` | `.claude/agents/<name>.md` | `.github/agents/<name>.agent.md`              |
| Instruction | `.cursor/rules/<name>.mdc` | `.claude/rules/<name>.md`  | `.github/instructions/<name>.instructions.md` |

Cursor and Copilot share the `.agents/skills/` root, so a mixed-target install
deploys each skill once. `references/`, `scripts/` and `assets/` ship alongside
`SKILL.md`.

`apm targets --json --all` reports `cursor` as `active` here because the
repository root keeps a `.cursor/settings.json`; `claude` and `copilot` show as
`inactive`. This is detection only — targets are always passed explicitly, and no
tool folder is created to influence detection.

## `apm.lock.yaml`

Generated, committed, and never hand-edited. Regenerate with `apm install`.

- `lockfile_version`, `apm_version: 0.32.0`, `dependencies: [...]`.
- `deployments:` — one entry per deployed path with `target`, `value`,
  `content_hash` (sha256) and ownership. Directories carry `content_hash: null`.
- Shared skill deployments under `.agents/skills/` are recorded with
  `target: legacy`, not `target: cursor` or `target: copilot`.
- `local_deployed_files` and `local_deployed_file_hashes` list the deployed tree
  and its hashes; `apm audit --ci` and bundle integrity checks compare against
  them.
- `apm install --frozen` refuses to run only when the lockfile is **missing**.
  With local dependencies it re-resolves `apm.yml`, rewrites a stale lockfile
  and exits `0` (`Lockfile presence verified`). Regenerate with `apm install`
  after editing a manifest or any primitive, and commit the result. CI fails if
  the lockfile changes after install.
- Transitive local dependencies carry an `anchored_local_path` and `local:`
  owners that APM writes as absolute paths. Normalise them with
  `scripts/relativise_lockfiles.py` after installing; never edit them by hand.

## Validate, audit and pack

- `apm compile --validate` needs at least one agent or instruction in `.apm/`. On
  a package that ships only skills it exits `1` with `No instruction files found
  in .apm/ directory` — until an install has materialised the deploy targets,
  after which it exits `0` and prints `Validated 0 primitives`. Declaring
  `type: skill` changes neither outcome. **Always install before validating.**
  It counts agents (reported as `chatmodes`) and instructions, inspects no skill,
  and enforces no frontmatter. Do not treat it as a contract gate.
- `apm audit --ci` is the real gate for a lockfile and its deployed tree. It runs
  nine or ten baseline checks plus drift detection and replays the install into a
  scratch tree; it also skips gitignored deploy paths automatically, which is what
  makes it usable here. In `packages/default-stack`, run `apm install --frozen`
  first: its committed, relativised lockfile reports drift in p-stack's files,
  which `docs/DEPENDENCY-CONTRACTS.md` explains. Do not edit the lockfile to fix
  it.
- **`apm audit --ci` cannot replay a lockfile that records a local package
  twice.** If a local package is reachable directly *and* transitively *and* it
  parents another local package, the drift replay fails with `ambiguous
  resolved_by parent ...: 2 local dependencies share that repo_url`. Re-running
  `apm install` rewrites the same duplicate. No package here triggers it:
  `default-stack` reaches `coding-style`, `p-stack`, `pr`, `repo-maintenance`
  and `review` twice, and `s-stack` reaches `deep-interview` and `review`
  twice, but none of the six has a dependency of its own. Giving any of them a
  sibling dependency would break the audit of the package that reaches it
  twice. The repro is in
  `docs/DEPENDENCY-CONTRACTS.md`.
- `apm pack --archive -o ./dist` emits a **Claude plugin bundle** (default
  format) as a `.zip`; installing it round-trips the file inventory but not
  per-target instruction translation. `apm pack --format apm` is not a
  substitute: it reports `No deployed files found -- empty bundle created` and
  writes only the embedded lockfile.
- **Pass `--target` to `apm pack`.** Without it, `apm pack` detects the target
  from the filesystem. On a clean checkout no target folder exists, so detection
  returns the `minimal` pseudo-target, the embedded lockfile records
  `pack.target: minimal`, and the bundle cannot be installed: `apm install` fails
  with `Error installing dependencies: 'minimal'`. The flag is marked deprecated
  in 0.32.0 and its value is documented as informational metadata, but
  `apm install` does read `pack.target`.
- Packing writes `.claude-plugin/plugin.json` and `.github/plugin/plugin.json`
  into the package directory. Those are build output and are gitignored.
- Never add `--force`, `--trust-transitive-mcp`, `--allow-insecure`, `--no-policy`
  or any other policy-bypass flag to make a check pass.

## Versioning: bump every changed package

**Before opening or updating a PR, run `python3 scripts/versioning.py bump`
and commit the result.** Consumers pin a range such as `#^0.1.0`, which APM
resolves against the `<name>--v<version>` tags on the remote, so a package
change merged without a bump never reaches them.

- A package counts as changed when its `apm.yml`, anything under `.apm/` or its
  `apm.lock.yaml` differs from `origin/main`. These are the same paths the
  pre-commit hook seeds from.
- `bump` raises the patch version of every changed package and of every
  package that depends on one, directly or transitively. Each lockfile records
  its siblings' versions, so a dependent's lockfile changes too. It then
  reinstalls the bumped packages and relativises their lockfiles. It skips a
  package that is already ahead of `origin/main`, so it is safe to rerun after
  every commit. Pass `minor` or `major` for a larger bump. Under `0.x`, `^0.1.0`
  accepts only `0.1.x`, so a minor bump is a breaking release for consumers.
- `python3 scripts/versioning.py check origin/main` is the CI gate. It fails
  when a changed package's version is not greater than the base's. Because the
  `main` ruleset requires an up-to-date branch, a PR whose base moved must
  rebase and rerun it, which catches two PRs that bump to the same version.
- On every push to `main`, the `tag` job creates a lightweight
  `<name>--v<version>` tag for each version that has none, and pushes it. Never
  create, move or delete these tags by hand. The tags are lightweight because
  APM 0.32.0's resolver ignores peeled `^{}` refs and records the SHA of the
  tag ref itself, which for an annotated tag is the tag object, not the commit.

## Live trials

`docs/trials/` holds a record for each noticeable change being tried in live use.
While a record's `status` is `open`, do not restore text it lists as cut or undo its
changes: the `guidance-retro` skill's verdict decides that. The record format is in
`packages/foundry-maintenance/.apm/skills/guidance-retro/references/trial-record.md`.

## Updating p-stack from upstream

`packages/p-stack` is an adapted port of
[cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack), and
`packages/p-stack/upstream.json` pins the upstream commit it is based on. Run
`uv run scripts/pstack_upstream.py status`, then `sync`, which three-way merges
each upstream change since the pin into the mapped local file and moves the pin.
Resolve the conflict markers it leaves, re-applying the British English and
target-neutral adaptations, then bump and test as for any package change. The
path mapping, and the lists of upstream-only and local-only files, live in the
script; `status` reports drift when a file falls outside them, and exits `1`.

## CI

`.github/workflows/ci.yml` runs `pre-commit` plus a job for each of p-stack's
script test suites, which `packages/p-stack/README.md` describes, and a
`data-visualisation-tools-tests` job that runs the data-visualisation tools'
unit tests with `uv run --frozen`, a `foundry-maintenance-tests` job for
`packages/foundry-maintenance/tests`, an `s-stack-launcher-tests` job that
installs tmux and runs `packages/s-stack/tests`, and a `claude-code-usage-tests`
job for `packages/claude-code-usage/tests`. `pre-commit`
checks out the full history, installs the CLI with `microsoft/apm-action@v1` and
`setup-only: true`, then runs `.githooks/pre-commit`. `setup-only` matters: the action must not
install packages itself, or it would rewrite lockfiles before the hook could
see them. The action's `apm-version` input defaults to `0.14.0`, so always pass
`apm-version: "0.32.0"`.

CI runs on pull requests and manual dispatch, not on pushes to `main`. A newer push
to a pull request cancels the older run, whose `CI passed` check then fails on
the old commit, and every job stops after 15 minutes. On a
pull request the hook's range is `origin/<base>...HEAD`. A manual run sets
`FOUNDRY_CHECK_ALL=1` and checks every package. The Tier 1 suite is local:
`bash tests/structural/run-tier1.sh`.

`versions` runs the `tests/versioning` and `tests/pstack_upstream` unit tests
and `scripts/versioning.py check` over the same range.

`ci-passed` (check name `CI passed`) is the only required status check in the
`main` ruleset, which also requires the branch to be up to date before merging.
Because main only squash-merges, the commit that lands is the merge result CI
tested, so main needs no second run. Add every new job to `ci-passed`'s
`needs`, or a failure in it will not block merging. `ci-passed` runs with
`if: always()` because a job whose dependency failed is skipped, and GitHub
counts a skipped required check as passing.

`.github/workflows/tag.yml` runs `tag` on each push to `main`. It pushes the new
`<name>--v<version>` tags with the job's `contents: write` token. Tags pushed
with `GITHUB_TOKEN` start no further workflow runs.

## Generated-file policy

- Commit `apm.yml`, `README.md` and `apm.lock.yaml` per package. At the root,
  commit `apm.yml` but not `apm.lock.yaml`, which is gitignored.
- Commit each package's `.gitignore`, even though it is generated and the root
  `.gitignore` already ignores `apm_modules/`. `apm install` appends
  `# APM dependencies` and `apm_modules/` to the `.gitignore` in its working
  directory whenever that exact line is absent there, so a package without one
  grows an untracked file on the next install and dirties the tree. Twenty-two
  byte-identical 33-byte files are the expected end state.
- Never commit deploy output. `.gitignore` excludes `apm_modules/`, `dist/`,
  `build/`, `.claude/`, `.agents/`, `.cursor/rules/`, `.cursor/agents/`,
  `.github/agents/`, `.github/instructions/`, `.github/plugin/` and
  `.claude-plugin/`.
- `.github/workflows/` must stay tracked, so `.github/` is never ignored
  wholesale.
- `.cursor/settings.json`, `.vscode/`, `assets/`, `LICENSE`,
  `.markdownlint.json` and the repo-owned `.markdownlint-cli2.jsonc` ignore list
  are preserved, not generated.

## Pre-commit checks

Enable them once per clone:

```bash
git config core.hooksPath .githooks
```

`.githooks/pre-commit` lints staged markdown with `markdownlint-cli2` 0.14.0
(`README.md`, `CHANGELOG.md`, `AGENTS.md`, and markdown under `packages/`,
`docs/` and `tests/`), using `.markdownlint.json` and
`.markdownlint-cli2.jsonc`. It resolves the linter with `npx`. It then runs
`tests/structural/check_root_manifest.py` on every run. When the commit
also stages `apm.yml`, anything under `.apm/`, or `apm.lock.yaml`, it runs
`apm install --frozen --target cursor,claude,copilot` in that package and in
every package that depends on it (directly or transitively), then refuses the
commit when `git diff` of `apm.lock.yaml` is non-empty after normalising it with
`scripts/relativise_lockfiles.py`. A stale lockfile is left
rewritten in the worktree. Unstaged edits under the same package abort the
lockfile half first, so the install cannot mix them into the lockfile. CI runs
this script; it does not stage a commit, and instead sets `FOUNDRY_DIFF_RANGE`
or `FOUNDRY_CHECK_ALL=1` (the latter lints the whole markdown set and every
package). Set `FOUNDRY_SKIP_LOCKFILE_HOOK=1` to skip the lockfile half.
Markdown lint still runs, as does a check in every mode that refuses any
`<<<<<<<` or `>>>>>>>` conflict marker in the index, because
`scripts/pstack_upstream.py sync` moves the pin even when it leaves markers.
`APM`, `APM_TIMEOUT`, `APM_TARGETS` and `MARKDOWNLINT_CLI2_VERSION` override the
CLI, the per-call bound, the target list and the linter pin.

## Local Tier 1 suite

`bash tests/structural/run-tier1.sh` runs the primitive validator, the root
manifest check, the secret scan, the per-package matrix (`install --dry-run`, `install --frozen`,
`audit --ci`, `compile --validate`, `pack --dry-run`, in that order),
scratch-consumer installs per target with a full file inventory, instruction
scoping translation, archive packing and install, tamper rejection, the
missing-sibling failure and a tracked-file stability check. Set `APM=` to point
at a different CLI, `APM_TIMEOUT=` to change the per-call bound, and
`APM_TARGETS=` to narrow the target list.

**Run it outside the agent sandbox.** APM creates a `.cursor/` directory inside
its resolution staging areas regardless of which `--target` values were passed,
and the Cursor sandbox denies every write beneath a `.cursor` path with
`[Errno 1] Operation not permitted`. Inside the sandbox, `install --frozen` and
`audit --ci` therefore fail for any package with dependencies, and the
scratch-consumer installs fail, none of which reflects a repository defect. The
sandbox also blocks the CLI's lifecycle lock at `$HOME/.apm/`, so point `HOME` at
a writable directory when the real one is read-only.

## Python tooling

The repository is one [uv](https://docs.astral.sh/uv/) workspace. The root
`pyproject.toml` declares it with the member glob `packages/*/tools`, and the
root `uv.lock` pins every member's dependencies. A package that ships Python
build tools keeps them in `packages/<name>/tools/` with their own
`pyproject.toml`. Run those tools and their tests with `uv run` from anywhere in
the repository; it syncs the shared `.venv/` at the root first. After changing a
member's dependencies, run `uv lock` and commit `uv.lock`. The repository-level
scripts under `scripts/` and `tests/` are not members. Most run with `python3`;
`scripts/pstack_upstream.py` and its tests declare their interpreter in inline
[PEP 723](https://peps.python.org/pep-0723/) metadata and run with `uv run`,
which builds an isolated environment from that block rather than syncing the
workspace.

## British English

Write prose and documentation in British English.
