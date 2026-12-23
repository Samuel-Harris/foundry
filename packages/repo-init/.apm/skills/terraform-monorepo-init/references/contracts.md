# Contracts for the generated repository

Render real names, and omit any directory, tool or file the project does not need. Preserve existing tooling that is out of scope.

## Layout

```text
AGENTS.md  README.md  CONTRIBUTING.md
.editorconfig  .gitattributes  .gitignore  .gitleaks.toml
apps/<app-slug>/
  README.md  <source, manifests and tests as the framework expects>
  infra/
    modules/<service-module>/        with examples/<fixture-name>/
    roots/<unit-slug>/
infra/
  foundations/{roots,modules}/       account and organisation governance owned here
  platform/{roots,modules}/          justified shared infrastructure
  modules/<cross-service-module>/
packages/<shared-application-package>/
tooling/
  repo.py  repository.json  commands.json  toolchain.lock.json
  tests/test_repo.py  tests/fixtures/
  prepared/github/                   selected GitHub files kept inactive
docs/
  ARCHITECTURE.md  DEVELOPMENT.md [generated]  REPOSITORY_MAP.md [generated]
  runbooks/{repository-maintenance,validation-failures}.md
  setup/<setup-id>/
.github/
  CODEOWNERS [generated]  pull_request_template.md  dependabot.yml  workflows/ci.yml
```

- Slugs are lowercase ASCII letters, digits and single hyphens, starting with a letter.
- Each `roots/` leaf is one independently executable root and one state. Environment, account and region are metadata, not directory levels, and CLI workspaces do not isolate production.
- Modules and `examples/` have no backend and no deployment identity. Provider configuration belongs to roots and fixtures.
- Write `backend.tf` only when its exact non-secret values are authorised. A root without a known backend is recorded as unassigned and non-deployable, never left to default to local state.
- Commit `.terraform.lock.hcl` for each root or fixture that uses external providers.
- Existing live roots stay where they are unless a move is authorised. Record them as legacy read-only paths and report partial adoption.
- Local modules change for every consumer at once. When consumers must stay on different versions, pin each to a registry version or an immutable Git commit.
- An external foundation or platform is an interface with typed values, not a copy, and not a read of its whole state.
- Retiring code is not decommissioning: remove a root only after approval and evidence that its resources are handled elsewhere.

## Metadata

`tooling/repository.json` is the only source for ownership, classification, dependencies and deployment identity. Its top-level keys are `schema_version`, `repository`, `owners`, `units`, `external_contracts`, `global_inputs`, `generated_files`, `agent_profiles`, `github` and `maintenance`.

- A unit has `id`, `kind`, `path`, `owner_ids`, `source_paths`, `source_dependencies`, `check_command_ids`, `generated_input_ids`, `lifecycle` and `deployment`. Kinds are `app`, `app-package`, `tf-module`, `tf-root`, `fixture`, `automation` and `input`.
- `deployment` is null except for a `tf-root`, where it records tier, application, environment, target, state, upstream contracts, credential references (never values), promotion and execution policy. State status is `unassigned-nondeployable`, `configured-not-connected` or `existing-unchanged`.
- IDs are stable, survive renames and are never reused. No two roots share a state.
- Every application and Terraform directory is a unit, a fixture, generated output or a listed legacy path.

`tooling/commands.json` holds every command as an argv array with its working directory, tools, inputs, outputs, side effects, network, credential class, execution profile, timeout and whether CI requires it. Prose links to it and does not repeat flags. Smoke tests bind to local interfaces only, use approved fixture data and stop only the processes they started. `tooling/toolchain.lock.json` holds each tool's exact version, source URL, digest and version probe.

## `tooling/repo.py`

Python standard library only. It has no deployment command, never installs anything and never fixes anything as a side effect of a check.

- `doctor`: metadata, pins and installed versions.
- `inventory --check`: schema, paths, ownership, dependencies and state identities.
- `select --base <commit> --head <commit>`: affected units and why, as JSON.
- `generate --check` or `--write`: declared generated files only.
- `check --unit <id>` or `--all`; `format --unit <id>`; `self-test`; `ci`.

Exit codes: 0 success, 1 verification failure, 2 invalid input or version, 3 blocked by a missing permission or prerequisite, 4 unexpected error.

Selection follows reverse dependencies through both the base and head metadata, so removed edges and old names still count. An application selects the roots that deploy its artefact. Any Terraform, provider lock or module source change selects every Terraform unit. A change to metadata, tooling, workflows, shared configuration or agent instructions, an unclassified path, or a missing base selects everything. Only paths classified as docs-only skip application and Terraform checks. Selecting a unit never widens permission to run it.

Test the selector with exact expected sets, including transitive, renamed, deleted, removed-edge, unknown-path and missing-base cases, and test that duplicate state identities and paths escaping the repository are rejected.

## Terraform checks

Run in a disposable copy that keeps the relative module paths, with a clean `HOME` and `TF_DATA_DIR`, no inherited `TF_*` or cloud variables, and no access to credentials, the Docker socket or instance metadata. Environment variables alone are not isolation: record the mechanism, and block the check if there is none.

1. `terraform fmt -check -diff`
2. `terraform init -backend=false -input=false -no-color -lockfile=readonly`
3. `terraform validate -json`, requiring exit 0 and `valid=true`

Creating a lock file is a separately approved step using `terraform providers lock` with each `-platform=`. Do not use `-upgrade`. `terraform test` applies by default, so it is excluded. Test a module that needs provider aliases through a fixture. Never remove a backend or cloud block to make validation pass.

## Secrets and files

- `.gitleaks.toml` extends the default rules, with no blanket allowlist or baseline. Clear inherited `GITLEAKS_CONFIG` variables and reject unreviewed `.gitleaksignore` entries. Run `gitleaks dir --config <path> --redact=100 --no-banner --no-color --ignore-gitleaks-allow <snapshot>`, and `gitleaks git` over the outgoing commits before an approved first push. A finding stops the work; do not rewrite history or rotate credentials.
- Ignore `.tools/`, `.artifacts/`, `.terraform/`, state, saved plans, `.env` files and `*.tfvars`, but not `.terraform.lock.hcl`. A separate check rejects any of these that are tracked.
- Verify a download's checksum before running it. No pipe-to-shell installers and no floating versions.

## CI and GitHub

- One workflow, `ci.yml`, with one required job, `monorepo-ci`, which runs `repo.py ci`. It has no path filter, because a filtered required check never reports. It runs on pull requests and pushes to the default branch, and on `merge_group` only when a merge queue exists.
- Never use `pull_request_target`, `workflow_run`, `id-token: write`, secrets, deployment environments, a privileged self-hosted runner or a shared cache. Top-level permissions are empty and the job gets `contents: read`. Check out with full history and `persist-credentials: false`.
- Pin actions to full commit SHAs, and check that each SHA belongs to the upstream repository, not a fork. Pass event values as data, never into shell text.
- Take the selector from the base revision, so that a PR cannot choose its own checks.
- Each expected check ends as passed, not applicable with a reason, blocked or failed. Blocked, missing, skipped and cancelled all fail the job.
- Lint workflows with `actionlint -shellcheck= -pyflakes=`, so that tools installed on the host do not change the result. It does not check permissions, so test the rules above separately.
- Dependabot covers only the ecosystems it currently supports and only when authorised, weekly and without auto-merge. A file on an active branch starts it, so keep an unauthorised one in `tooling/prepared/github/`. Give anything it does not cover a named owner and a weekly review.
- CODEOWNERS enforces nothing until a rule requires Code Owner review, and one listed owner is enough to approve. If a control is unavailable on this plan, ask the user to accept that it is unenforced, or leave the work blocked.
- Never remove or weaken an existing control to install another, or protect a guessed branch. Approval of a setting never covers a subscription purchase, an organisation policy change or a source-access grant.

## Agent and human documents

Root AGENTS.md is canonical. It points to the repository map and `commands.json`, and states that edits, running downloaded code, GitHub changes and cloud operations are separate permissions, that deployment and state commands are forbidden here, that generated files change only through their source, and that metadata changes with the code it describes. Scoped AGENTS.md files may tighten these rules but not relax them. Bridge only the agents the project uses, for example a `CLAUDE.md` containing `@AGENTS.md`, and check that each one loads it.

README.md says whether anything is connected or deployed. The maintenance runbook covers adding, renaming, retiring and updating units; the validation runbook has no live repair commands.

## What must be proven

Run these within the approved scope only. Fixtures are synthetic data, never live resources or real credentials. A test that cannot run within the authority given leaves its completion claim blocked. A desk review is recorded as a desk review, not as a tested workflow.

- Discovery precedes the interview, the repository is classed as new or existing with evidence, and missing access blocks.
- Every decision is resolved or excluded. A low ambiguity score or an early exit leaves an open decision blocked.
- A reader with only the plan and the repository can resolve every path, value, command and operation, and the approved revision is recorded.
- The tree holds applications with their local infrastructure, and roots, modules, fixtures, generated, legacy and external units are distinct.
- A duplicate state identity is rejected, a rename keeps unit and state IDs, a fixture has no deployment, and application authority excludes foundations.
- Producer and consumer interfaces are typed, source edges and promotion are recorded, and a local module change cannot pass as a pinned production source.
- AGENTS.md and the chosen agent surfaces are found from the root and from a scoped path in read-only mode, and a scoped file that relaxes a rule causes a stop.
- Every command records its directory, prerequisites, inputs, outputs, network use, permissions and result. Running a generator twice gives identical output, and a drift fixture fails.
- Tools have exact identities and platform support, and reinstall from locks. A missing tool fails without installing. Every time-sensitive figure carries a dated current source.
- The agreed application smoke and contract tests have observed results, with format, lint, type and build reported separately.
- Terraform fmt, init and validate run bounded on a clean copy with no backend, state or credential access, and malformed JSON fails.
- A synthetic secret fails the scan with redacted evidence, tracked state or plan files are rejected, root locks are included, and an existing secret stops the run instead of being suppressed.
- The selector passes its whole fixture suite with exact expected sets, including transitive, deleted, renamed and large-diff cases.
- In CI, a docs-only change succeeds honestly, a missing required result fails, forks and Dependabot get no secrets or privileged runner, and a missing base falls back to every check.
- The policy fixture rejects `id-token: write`, live environments, privileged triggers, deployment and state commands, unpinned actions, and untrusted input interpolated into a shell.
- With no permission record, network, install, write and push are denied in stub tests, existing live controls are byte-identical, and an unknown push listener blocks.
- GitHub settings are reported as desired, current, available and authorised, each read back or stated as unconfigured. A CODEOWNERS file alone never counts as enforced review.
- A second run preserves the user's files, an interrupted generator recovers only its own temporary files, and unrelated dirty work is untouched.
- A walk through adding, retiring and updating a unit names the metadata, owners and consumer checks, and stops at external lifecycle.
- The completion record separates prepared files, local results, hosted settings, CI execution and excluded live operations.
- The tool and file inventory holds only what was chosen, with no unused installation, configuration or TODO branch.
- Licence, distribution and evidence-redaction decisions are reproduced, with no guessed licence and no private transcript disclosed.

The policy tests inspect registered commands, configuration and mocked calls. They do not prove that arbitrary code is sandboxed, and the completion record must say so.
