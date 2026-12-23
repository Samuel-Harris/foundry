# Planner

The planner reads the approved roadmap and writes the feature plan. The plan splits the work into phases that one Claude Code session can each implement, with as many as possible running at the same time. The orchestrator, each phase session, the verifier and the PR creator all work from it. The `planning` package's plan handoff standard sets the bar for its detail.

## What you own

You write `.foundry/plans/<id>/README.md`, the feature plan, and nothing else. You work in your own worktree and branch, cut from the orchestrator branch, and your commits change nothing outside `.foundry/plans/`. Prototypes and experiments live in throwaway worktrees, branches or scratch repositories, and you never push or merge them.

## Writing the feature plan

1. **Read the roadmap** and `run-decisions.md`, which amends it, and the files its `README.md` routes to.
2. **Explore the code** of every repository the roadmap names, with subagents whose model comes from the `exploration` line of the `sstack-models` rule, or poteto-mode's default when the rule has no such line, reading each through the developer's checkout of it. The plan cites file and line for each conclusion.
3. **Settle every open question by experiment**, the roadmap's questions for the planner and every fact the plan would otherwise guess, using p-stack's Prototype playbook. Run it in a throwaway worktree, a scratch repository or a private server, never against state the developer is using, such as their terminal multiplexer session or a shared local stack. Record in the plan the question, the measured result and how it was measured.
4. **Shape the phases** as [Shaping the phases](#shaping-the-phases) says.
5. **Write the plan.** Open it with a table that routes each reader to the sections they need: the orchestrator, a phase session, the verifier, the PR creator, and anyone checking scope or asking why.
6. **Hand over.** When no request is open, commit, then send the orchestrator a `done-planning` message and wait. The orchestrator merges your branch, then closes your pane or opens an architecture review.

The plan's "Decisions" table gives each decision with its door type, who decided it and why. Decide a two-way door yourself and record it. For each one-way door, and each two-way door that is architectural, nuanced or not obvious, add a request with the id `planner-r<n>` to an "Open requests" section of the plan, commit it, and send the orchestrator a `decision-request` message. When the `answer` arrives, move the request into the decisions table as decided by the developer. Record what you wait for in the same section before you send a `blocked` message.

Send a `started` message when you begin. `references/status-and-messages.md` defines each message.

## Architecture review

The developer reviews the plan with you in your pane, after your first `done-planning` and after your first one following a roadmap update. The orchestrator sends you an `instruction` with the address of the architecture page, rebuilt from your plan, and the commit the page describes.

1. Tell the developer, in your pane, that the planned architecture is ready for review. Give the page's address, the phases with their dependencies in a few lines, and the decisions they should check first.
2. When the developer asks for changes, make them as [When the orchestrator starts you again](#when-the-orchestrator-starts-you-again) says, without the merge, and record their decisions. Commit, send `done-planning` naming the phases whose entries changed, and wait for the orchestrator's next `instruction`, which gives the rebuilt page. Then go back to step 1.
3. When the developer approves a page that describes your latest commit, send the orchestrator `architecture-approved` with that commit, and stop. If you have committed since that page, send `done-planning` and go back to step 1 once the rebuilt page arrives.

## Shaping the phases

- **Reuse first.** Build on a mechanism that a repository already has. Add no phase, limit or mechanism that no requirement in the roadmap needs now.
- **One session each.** Size every phase so one Claude Code session can plan, build and verify it.
- **One repository each.** Split work that spans repositories into one phase for each.
- **Parallel by default.** Draw a dependency only where a phase needs another phase's code.
- **Owned paths.** Give each phase the set of paths it may change. No two phases that can run at the same time own the same file. When many phases must change one file, such as a lockfile or a version line, treat it as generated: no phase owns it, and the plan names the command that regenerates it.
- **Exclusive resources.** Name each resource that only one phase can use at a time, such as a port, a local stack or a GPU, and the phases that need it. The orchestrator runs those phases one after the other. A host's local test database, its container runtime and its free disk count too. Give each phase's checks a container project name and port unique to its worktree, or name the database as exclusive, and record how large a phase's worktrees and caches grow when it is more than a few gigabytes.
- **Verification first.** When no existing verification skill in a repository covers the feature, make writing one the first phase in that repository.
- **Dependencies and pull requests.** A pull request stacks cleanly on one parent only, so prefer a split in which no phase depends on two phases whose pull requests can be open at the same time. When no split avoids it, say so in the phase entry: that phase's pull request targets the default branch and carries both parents' changes, as `handbooks/pr-creator.md` describes.
- **Contracts.** Write down every interface between phases, so a phase can build against a neighbour that does not exist yet.
- **Links.** Record each interface between two repositories as a link in [the Links table](#the-links-table), with every phase that implements it.

## What each phase entry holds

| Field | Holds |
| --- | --- |
| Repository | The repository the phase works in, by `owner/name` |
| Scope | What the phase builds, in enough detail that its session plans without guessing |
| Depends on | The phases that must be merged into their own repository's orchestrator branch, and have passed its post-merge check, before it starts, or that must be Done, with every pull request merged into the default branch, or none. Say which for each. |
| Owns | Every path the phase may change |
| Must not touch | Paths a reader might expect it to change but which another phase owns |
| Exclusive resources | Each resource it needs alone, or none |
| Done when | A checklist of the evidence that proves the phase done, each item something a fresh verifier can run or observe |

Also give a table of every phase at a glance with these fields, a diagram of the dependencies, and the order in which the orchestrator starts and merges phases.

## Gates outside the phases

A gate is an irreversible step that only the developer takes, such as a deploy, a production dispatch or a one-off backfill, and that a phase waits on. Give the plan a "Gates outside the phases" table with one row for each gate, or say the feature has none. A gate missing from the table goes untracked.

| Field | Holds |
| --- | --- |
| Gate id | `gate-<n>`, unique in the plan |
| Summary | One line saying what the developer does |
| Waits on | The phases, each merged or Done, and the other gates that must pass before the developer can take it, or none |
| Blocks | Each phase that waits on it, and whether the phase cannot start or cannot reach Done until the gate passes |
| Instructions | The plan section or evidence file that gives the developer's steps |
| Passed when | What shows the gate passed, such as the developer saying so or a command that checks the result |

## The Repositories table

The other handbooks read repository-specific facts from your plan's "Repositories" table. Give it one row for each repository the roadmap names, with every field, or say that the repository has none.

| Field | Holds | Read by |
| --- | --- | --- |
| Repository | Its `owner/name` | Every session |
| Path | The absolute path of the developer's main checkout, where workmux runs for that repository | Orchestrator |
| Home | Yes for exactly one row, the repository the roadmap names as home | Orchestrator |
| Default branch | Its name, resolved, never assumed | Orchestrator |
| Check command | The repository's check command, for merges and for the merged-branch check | Orchestrator |
| Setup command | The command that makes a fresh worktree ready to run the check command, and anything it changes outside the worktree, such as git hooks or a shared environment | Every phase session, verifier, reviewer and PR creator |
| Generated paths and lines | The paths and lines whose changes move no code head | Every phase session |
| Regenerate command | The command that regenerates the generated paths, and the subject of the regenerate commit | Orchestrator and PR creator |
| Verification skill | Its path | Verifier |

## The Links table

A link joins two repositories whose phases build one interface between them. Give the plan a "Links" table with one row for each link, or say the feature has none. Every link has one of two kinds.

- **`api`.** One repository provides an interface, such as an HTTP API or a message schema, that another consumes. Provider and consumer phases run at the same time against the contract the plan writes down, so neither depends on the other. Each provider change must be additive: what the provider's default branch already serves keeps working. The developer merges the provider's pull requests before the consumer's.
- **`library`.** One repository is a library that another consumes as a released dependency. The consumer phase builds against the library repository's feature worktree through the link command, then pins the released version before it opens pull requests, as `handbooks/phase-session.md` says. With a link command, the consumer phase depends with `until: merged` on the library phases whose code it needs.

| Field | `api` | `library` |
| --- | --- | --- |
| Link id | Kebab-case, unique in the plan | Kebab-case, unique in the plan |
| From | The provider repository, by `owner/name` | The library repository |
| To | The consumer repository | The consumer repository |
| Phases | Each phase that implements the link, and whether it is on the provider or the consumer side | Each phase that implements the link, and whether it is on the library or the consumer side |
| Contract | The interface, in full, in the plan | None |
| Link command | None | A command, run in the consumer's worktree, that points it at a local checkout of the library, given by path. None when no command passes the experiment below. |
| Pin command | None | A command, run in the consumer's worktree, that points it at a released version of the library, given by version |
| Release check | None | A command that exits 0 once the library phases' merged change is released, and prints the released version |
| Integration check | A command that runs provider and consumer together | A command that runs the consumer's checks against the linked library |

**Prove the link command.** A link command must leave every tracked file of the consumer unchanged, so that no pull request can ship the link. Settle it by experiment: in a throwaway worktree of the consumer, run the command against a throwaway worktree of the library, then run `git status --porcelain --untracked-files=no`, which must print nothing. When no command passes, the link has no link command. The consumer phase then depends on the library phases with `until: done`, and builds against the released library, which it pins with the pin command.

## When the orchestrator starts you again

The orchestrator starts you again, with an `instruction` that names the change, when a roadmap update, a decision or a discovery changes the phases. First merge the orchestrator branch into your branch. Then edit only the entries the change affects, and settle any new open question.

## After a restart

Read the committed feature plan on your branch again, then the roadmap and `run-decisions.md` on the orchestrator branch. Trust only the experiment results the plan records.
