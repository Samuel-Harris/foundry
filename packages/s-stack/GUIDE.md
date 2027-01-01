# s-stack guide

s-stack runs one large feature as a group of Claude Code agents, each with one role. A spec writer, an orchestrator and a planner run as sessions in their own [tmux](https://github.com/tmux/tmux/wiki) panes. The orchestrator builds the feature in phases that run at the same time, each by subagents in its own git worktree. Fresh agents check each phase, which then opens draft pull requests for you to review.

This guide explains how the parts fit together, then how to run a feature. The rules themselves live in the `sam-mode` skill and its handbooks. Each section below names the file that owns its rules, so you can read further.

| File | Owns |
| --- | --- |
| [`SKILL.md`](.apm/skills/sam-mode/SKILL.md) | The rules for every agent: artefacts, states, branches, pull requests and decisions |
| [`references/status-and-messages.md`](.apm/skills/sam-mode/references/status-and-messages.md) | The status file, the code head, the merge rule, waivers and every message |
| [`references/afk-mode.md`](.apm/skills/sam-mode/references/afk-mode.md) | AFK mode: decisions, parks and usage while you are away |
| [`handbooks/`](.apm/skills/sam-mode/handbooks/) | One handbook for each role |
| [`scripts/launch.sh`](.apm/skills/sam-mode/scripts/launch.sh) | Starting, closing and removing sessions, placing their panes, and adding and removing phase worktrees |
| [`scripts/doctor.sh`](.apm/skills/sam-mode/scripts/doctor.sh) | The checks behind `launch.sh --doctor`, of the requirements and of the disk past runs hold |
| [`assets/status-board.html`](.apm/skills/sam-mode/assets/status-board.html) | The status board page and its data schema |
| [`scripts/context-size.py`](.apm/skills/sam-mode/scripts/context-size.py) | Reading the orchestrator's context size from its transcript, so it knows when to start itself afresh |
| [`scripts/afk-watchdog.sh`](.apm/skills/sam-mode/scripts/afk-watchdog.sh) | Keeping the Mac awake and the watchdog that restarts the orchestrator, in AFK mode |
| [`assets/usage-mod/`](.apm/skills/sam-mode/assets/usage-mod/) | The tool that gives the orchestrator the plan's usage figures |

## When to use it

Use s-stack for a large feature that splits into several phases, some of which can run at the same time.

Do not use it for a small patch or a minor bug fix. One Claude Code session in p-stack's `poteto-mode` handles those with far less overhead. s-stack builds on `poteto-mode` and replaces none of it. Every session and phase agent reads `poteto-mode` for how to work, and its handbook adds only what is specific to s-stack.

## The roles

Three roles run as main sessions, each started by the launcher in its own pane. The orchestrator runs each phase through phase agents, which are its subagents, and a phase agent starts the last three roles as subagents of its own.

| Role | Kind | Does | Handbook |
| --- | --- | --- | --- |
| Spec writer | Main session | Interviews you and writes the feature roadmap. An update spec writer edits the approved roadmap later. | [`spec-writer.md`](.apm/skills/sam-mode/handbooks/spec-writer.md) |
| Orchestrator | Main session | Runs the feature. Starts sessions and phase agents, merges finished phases, relays your decisions and feedback, and keeps the status board current. Never writes code. | [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md) |
| Planner | Main session | Turns the roadmap into a feature plan of phases, each sized for one agent | [`planner.md`](.apm/skills/sam-mode/handbooks/planner.md) |
| Phase agent | Subagent of the orchestrator, a fresh one for each leg of a phase | Plans, builds and gates one phase, and alone changes its state | [`phase-agent.md`](.apm/skills/sam-mode/handbooks/phase-agent.md) |
| Verifier | Subagent of a phase agent | Runs the phase's code and checks its behaviour | [`verifier.md`](.apm/skills/sam-mode/handbooks/verifier.md) |
| Reviewers | Subagents of a phase agent | Try to break the change, on two model families | [`reviewer.md`](.apm/skills/sam-mode/handbooks/reviewer.md) |
| PR creator | Subagent of a phase agent | Turns the verified phase into draft pull requests and keeps them current | [`pr-creator.md`](.apm/skills/sam-mode/handbooks/pr-creator.md) |

You talk to the spec writer, the orchestrator, and the planner while you review the planned architecture. Every other question for you comes through the orchestrator. A phase has no pane. To steer one, tell the orchestrator, which passes your instruction on.

A phase runs as **legs**. The orchestrator starts a phase agent, which works until the phase must wait for a decision, your review or something else, then commits its state and reports. When a message gives the phase more work, the orchestrator starts a fresh phase agent, which continues from the committed state. [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#phase-agents) owns the rules.

The diagram shows who starts whom, with solid arrows, and who talks to whom, with dotted arrows. Phases never message each other.

```mermaid
flowchart TD
    dev([You])
    spec[Spec writer]
    orch[Orchestrator]
    plan[Planner]
    upd[Update spec writer]
    phase[Phase agents, at most one at a time for each phase]
    sub[Verifier, reviewers and PR creator]
    gh[(Draft pull requests on GitHub)]

    dev <-.->|interview| spec
    dev <-.->|decisions and feedback| orch
    dev <-.->|architecture review| plan
    spec -->|starts| orch
    orch -->|starts| plan
    orch -->|starts| upd
    orch -->|starts| phase
    plan -.->|messages| orch
    upd -.->|messages| orch
    phase <-.->|briefs, messages and reports| orch
    phase -->|starts| sub
    sub -->|opens| gh
    dev -.->|reviews and merges| gh
```

A message is never the record. A sender commits each fact to its own file first and then sends the message, so a lost message costs time and loses nothing. [`references/status-and-messages.md`](.apm/skills/sam-mode/references/status-and-messages.md#messages) lists every message kind.

## The phase lifecycle

Every phase moves through seven states: Spec, Plan, Implement, Verify, Review, PR and Done. A phase moves forward one state at a time and skips none. It can move back any number of states. Only the phase agent changes its phase's state, by committing its status file.

The first phase agent commits the status file in Plan. A phase returns to Spec only after a roadmap update touches it, and it waits there until the planner has revised the plan and you have approved the planned architecture.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Plan: first leg starts
    Spec --> Plan: move-back to Plan
    Plan --> Implement: phase plan committed
    Implement --> Verify: built, quick-review passed, orchestrator branch merged
    Verify --> Review: VERIFIED or WAIVED
    Verify --> Implement: NOT VERIFIED or INCONCLUSIVE
    Review --> PR: CLEAR or WAIVED
    Review --> Implement: SIGNIFICANT
    PR --> Done: every pull request merged
    PR --> Implement: fix round or a needed code change
    Done --> Implement: code head changed after Done
    Done --> [*]

    note right of Spec
        Any state can move back to Spec
        after a roadmap update, or to Plan
        after the planner revises the plan.
    end note
```

The back edges come from these events.

| Event | Moves the phase back to | Owner |
| --- | --- | --- |
| The verifier returns NOT VERIFIED or INCONCLUSIVE | Implement | [`phase-agent.md`](.apm/skills/sam-mode/handbooks/phase-agent.md#verify) |
| The reviewers find a significant problem | Implement | [`phase-agent.md`](.apm/skills/sam-mode/handbooks/phase-agent.md#review) |
| You review a pull request, a check fails, or a conflict with the default branch reaches the phase | Implement | [`phase-agent.md`](.apm/skills/sam-mode/handbooks/phase-agent.md#fix-rounds) |
| Merging the orchestrator branch moves the code head while the phase is in Verify or later | Implement | [`phase-agent.md`](.apm/skills/sam-mode/handbooks/phase-agent.md#messages-from-the-orchestrator) |
| An instruction asks for a code change in Verify, Review, PR or Done | Implement | [`phase-agent.md`](.apm/skills/sam-mode/handbooks/phase-agent.md#instructions-from-the-developer) |
| A check on the orchestrator branch fails after the phase merged | Implement | [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#merging-a-phase) |
| A Done phase's branch gains commits that move its code head | Implement | [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#finishing-a-phase) |
| The planner revises the phase's plan entry | Plan | [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#starting-the-feature) |
| A roadmap update changes behaviour the phase builds | Spec, then Plan | [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#roadmap-updates) |

There is no blocked state. A phase that waits for an answer, a blocked merge, your review or a `move-back` stays in its state and sets `waits_for` in its status file to one line saying what it waits for.

## One phase from start to finish

The sequence below follows one phase on the common path: no failed gate and one round of your review feedback. The message names are the ones [`references/status-and-messages.md`](.apm/skills/sam-mode/references/status-and-messages.md#messages) defines.

```mermaid
sequenceDiagram
    actor Dev as You
    participant O as Orchestrator
    participant P as Phase agents
    participant S as Subagents
    participant GH as GitHub

    Note over O: launch.sh --role phase adds the worktree
    O->>P: first leg, with its brief
    Note over P: Plan. Writes the phase plan.
    Note over P: Implement. Builds with delegates, runs quick-review<br/>on each layer, merges the orchestrator branch
    P->>S: Verify, with a fresh verifier
    S-->>P: VERIFIED at the code head
    P->>S: Review, with one reviewer, then a second on another model family
    S-->>P: CLEAR
    P->>S: PR, with a PR creator
    S->>GH: push branches, gh pr create --draft
    S-->>P: proof printed EQUAL, RECORD line
    P->>O: report with started, prs-open and state PR. The leg ends.
    Note over O: Merges the phase into the orchestrator branch,<br/>runs the post-merge check, and sends<br/>merge-orchestrator-branch to the other phases not yet in PR
    Dev->>GH: review comments
    O->>P: fresh leg, with the fix-round in its brief
    Note over P: Implement. Makes the fixes.
    Note over P,S: Verify and Review again for the new code head
    P->>S: PR creator
    S->>GH: push the fix commits
    P->>O: report with prs-open and state PR. The leg ends.
    Note over O: Merges the phase again
    Dev->>GH: merge every pull request of the phase
    O->>P: fresh leg, with an instruction that every pull request merged
    P->>O: report with state Done. The leg ends.
    Note over O: Merges the last status commits, then removes the worktree
```

One detail in the sequence is easy to miss.

- **The orchestrator merges before you do.** Once a phase sends `prs-open` and its verdicts cover its current code head, the orchestrator merges the phase branch into the orchestrator branch and runs the checks in that merge's blast radius. Phases that start later build on that merged code. Only your merge of a pull request into the default branch counts as merged on the board.

## Where state lives

Every fact lives in a committed file or in live state that git, tmux or GitHub reports. A session that restarts, or a phase agent that starts a leg, reads the files and continues.

### Repositories

A feature can span several repositories. The home repository is the one where you ran `/sam-mode start`. The roadmap names every repository and which is home, and the feature plan's Repositories table gives each one's checkout path, default branch, check command, setup command and regenerate command. Every phase works in exactly one repository and changes files there only. Each repository has its own orchestrator branch, `<feature>`, which the launcher cuts from that repository's default branch when the first phase starts there. A feature in one repository works the same way, with one row. [`SKILL.md`](.apm/skills/sam-mode/SKILL.md#repositories) owns the rules.

### Links between repositories

Phases in two repositories that build one interface are joined by a link, which the feature plan's Links table records. A link has one of two kinds.

- **`api`.** One repository provides an interface that another consumes. The provider and consumer phases run at the same time against a contract written in the feature plan, and each verifier checks its own side against it. The provider's change is additive, so either side can merge first. The board's **Ready for your review** tells you to merge the provider's pull requests first.
- **`library`.** One repository is a library that another consumes as a released dependency. The consumer phase builds against the library's feature worktree through a link command that changes no tracked file, which the planner proves by experiment. It waits in Review until you have merged and released the library's change, then pins the released version, passes both gates again and opens its pull requests, so none of them ships the link. When no such link command exists, the consumer phase starts only once the library is released.

Once every phase of a link has merged into its own orchestrator branch, each later phase merge into either repository also runs the link's integration check, in a scratch workspace of both orchestrator branches. A failure counts as a failed check of that merge. [`planner.md`](.apm/skills/sam-mode/handbooks/planner.md#the-links-table) defines a link, and [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#links) owns the checks.

### Files under `.foundry/`

Every file under `.foundry/` has one writer. Git tracks `.foundry/` on every repository's orchestrator branch and on every branch cut from one, so no repository of the feature may ignore it. A pull request branch never contains it. The roadmap, the feature plan and the tracker live only in the home repository. A phase's own files live on its phase branch, in its repository.

| Artefact | Path | Writer |
| --- | --- | --- |
| Feature roadmap | `.foundry/feature-roadmaps/<id>/` | Spec writer. The orchestrator writes only `run-decisions.md` in it. |
| Feature plan | `.foundry/plans/<id>/README.md` | Planner |
| Phase plan | `.foundry/plans/<id>/phases/<phase>.md` | That phase's agent |
| Status file | `.foundry/plans/<id>/status/<phase>.md` | That phase's agent |
| Evidence file | `.foundry/plans/<id>/status/<phase>-evidence.md` | That phase's agent |
| Check file | `.foundry/plans/<id>/checks/<phase>.md` | That phase's verifier |
| Tracker | `.foundry/plans/<id>/status/orchestrator.md` | Orchestrator |

`<id>` is the roadmap's directory name, `<date-time>-<feature>`. `run-decisions.md` records the decisions you make during the run. Each row amends the roadmap until a roadmap update folds it in.

A status file starts with a YAML header that a program can read: the state, the code head, every verdict, every pull request, open decision requests and the decisions made for the phase. The orchestrator reads each status file through git in the phase's repository, with `git -C <that repository's feature worktree> show <phase branch>:<path>`, so the orchestrator never reads inside a phase's worktree.

### Branches and worktrees

```mermaid
flowchart LR
    default[(Default branch)]
    orch["Orchestrator branch<br/>&lt;feature&gt;<br/>carries .foundry/"]
    planner["&lt;feature&gt;-planner"]
    update["&lt;feature&gt;-spec-&lt;n&gt;"]
    phase["&lt;feature&gt;-phase-&lt;phase&gt;"]
    prb["Pull request branches"]

    default -->|cut when the feature starts| orch
    orch -->|cut| planner
    orch -->|cut| update
    orch -->|cut| phase
    default -->|cut| prb
    phase -.->|PR creator carries commits| prb
    planner -.->|merged with --no-ff| orch
    update -.->|merged with --no-ff| orch
    phase -.->|merged by the orchestrator| orch
    prb -.->|you merge| default
```

- The first spec writer and the orchestrator share the feature worktree, on the orchestrator branch. The planner, each update spec writer and each phase get a worktree and branch of their own, which the launcher creates with [workmux](https://workmux.raine.dev). Once that work is merged into the orchestrator branch, the orchestrator removes its worktree and branch with `scripts/clean-worktree.sh`, which first stops the Docker Compose projects started in it, with their volumes and built images. Each phase removes its reviewers' worktrees the same way after each review. The script refuses, and deletes nothing, while a process works in the worktree or it holds uncommitted changes or unmerged commits.
- Every session's pane sits in the orchestrator's window, so `workmux remove` of the feature worktree closes that window, ends every session in it with the orchestrator's phase agents, and deletes the orchestrator branch. Start any session of your own, such as a cleanup or review session, in a worktree of its own, never in a run's worktree, so that removing it after it finishes cannot take the run with it. The orchestrator pushes each orchestrator branch to a private `origin` at every tick, so a removal costs a restart of the sessions, not the run's state.
- The PR creator cuts pull request branches from the default branch, or from the branch of the pull request they depend on. They hold the phase's commits and never `.foundry/`.
- No agent pushes an orchestrator branch, or a branch cut from one, in any repository, to a public remote unless you say so. The orchestrator pushes only orchestrator branches, and only to a private `origin`. The PR creator pushes only pull request branches.
- s-stack never assumes a default branch is `main`. It resolves each name from its repository.

### Panes

The launcher places every pane in the feature's tmux window. The orchestrator holds the first column after the workmux sidebar. Spec writers and the planner stack in its column, as in this example. Phases have no panes. The launcher tags each pane it starts with the session's name, and never splits a pane that is not tagged, so your own panes stay where you put them.

Every pane runs in your own tmux server, yours included. No agent runs `tmux kill-server`, and none ends a session, window or pane that the run did not start. The launcher's `--close` closes the panes the run started. A test that needs tmux starts its own server on its own socket and kills only that one. [`SKILL.md`](.apm/skills/sam-mode/SKILL.md#tmux) owns the rule.

```text
+---------+------------------------------+
| workmux | <feature>-orchestrator       |
| sidebar |                              |
|         +------------------------------+
|         | <feature>-planner            |
|         +------------------------------+
|         | <feature>-spec-1             |
+---------+------------------------------+
```

When the window has no room for another pane, the launcher exits with code 4 and the orchestrator starts the session once a pane closes.

### The status board and the architecture page

The orchestrator publishes two private pages for each feature and records their addresses in the tracker.

- **The status board** shows how the work is going. The orchestrator publishes it once from [`assets/status-board.html`](.apm/skills/sam-mode/assets/status-board.html) and then updates only its database, in one batch each tick. Every value comes from a status file, the feature plan, the tracker, workmux's status or a pull request's live state.
- **The architecture page** shows what is being built: a map of the system, its components, data model and main flows, each part marked as planned or built. A fresh subagent writes it, rebuilds it from the plan for each architecture review, and updates it after each phase merge that passes its check.

The board has seven sections under its header. In AFK mode the header also shows a notice with the mode's start, your expected return and its settings.

| Section | Shows |
| --- | --- |
| Decisions | Decision requests waiting for you, decisions the orchestrator took alone (`run-<n>`) and AFK decisions (`AFK-<n>`), each with its id and the decision in full |
| Permission prompts | Sessions waiting on a permission prompt, with the pane that shows it, and phases whose action the permission check refused |
| Ready for your review | Draft and open pull requests that are up to date and have no failing checks, grouped by pull request stack so that you review one stack at a time. A stack is the unmerged pull requests joined by `depends_on`, in any repository, and its heading reads `Stack of 3`, or `Stack of 3, 2 ready` when one of them is not ready. Stacks come first, then the rest under `Not stacked`. Inside a group each pull request comes after the pull requests it depends on and those it must merge after in another repository |
| Phases | A dependency map of the phases, then each phase's place in the seven states and whether a leg runs, which the board calls its session |
| Pull requests | Every pull request with its state, checks, base and whether it needs an update |
| Recent changes | The last 20 state changes |
| Heartbeat | When the orchestrator last ticked. The board marks itself stale after 40 minutes without a tick. |

The screenshot shows the board from the run that built s-stack, rendered from that run's data near its end. Nine of the eleven phases are Done, `afk-mode` is in PR, and nothing waits for you. The dependency map at the top of Phases draws a solid line where a phase needs another merged into the orchestrator branch, and a dashed line where it needs every pull request of the other merged into the default branch.

![The status board for the run that built s-stack: empty Decisions, Permission prompts and Ready for your review sections, 23 merged pull requests, 11 phases with their state steppers and dependency map, the last 20 state changes and a fresh heartbeat](docs/images/status-board.png)

The architecture page has no template. A subagent designs it for each feature. The two screenshots below come from the page the run that built s-stack published. The first shows its header, which names the commit it describes, its progress and the pull requests merged so far. The second shows its system map. The status board's address is redacted. These two and the board above show a run in which each phase was a session with its own pane. A phase now has none.

![The top of the s-stack architecture page: a summary, the commit and time it describes, progress with every phase built, the merged pull requests and a link to the status board](docs/images/architecture-top.png)

![The architecture page's system map: the Foundry packages s-stack depends on, the consumer repository, the tmux window with the launcher and each session, the published pages and GitHub](docs/images/architecture-system-map.png)

## The gates

A phase reaches PR only after two gates, each run by fresh subagents that did not build the phase.

### The code head and the merge rule

A verdict covers one code head. The code head is the newest commit on the phase branch that changes a file outside `.foundry/`. A commit that only records status leaves it where it is, and so does a clean merge of the orchestrator branch, because the merged code already passed its own gates. Generated paths and lines that the feature plan names, such as lockfiles and `version:` lines, also leave it where it is.

The merge rule decides when a phase may move to PR. The newest `verify` verdict must be VERIFIED or WAIVED, the newest `review` verdict must be CLEAR or WAIVED, and both must name the current code head. [`references/status-and-messages.md`](.apm/skills/sam-mode/references/status-and-messages.md#status-files) gives the exact command that computes the code head.

### Verify

The verifier runs the phase's real code the way its user would and checks it against the roadmap and the plans. It may edit verification code only, never product code.

- It works out the blast radius, which is every check whose files the phase's changes since the last VERIFIED code head touch, and runs those checks from every phase's check file.
- It adds the phase's own checks to its check file, `.foundry/plans/<id>/checks/<phase>.md`, which never reaches a pull request. A `## Rerun` section holds cheap, repeatable checks that later merges run again. An `## Evidence` section holds costly checks that only the phase's own verifier runs.
- It changes the verification skill only with a lasting asset that drives the real system end to end, which ships in the pull requests. A behaviour a unit or integration test can pin belongs in the product's test suite. When that test is missing, the verdict is NOT VERIFIED and the phase adds it in Implement.
- It adds formal verification where the phase adds concurrency, retries, a state machine or a parser.
- It checks prose that an agent follows, such as a skill or a handbook, with a cold read by a fresh subagent against an answer written down before the run.
- Once the checks pass, it breaks the code on purpose, in a scratch worktree, to prove the checks can fail. A mutant that every check lets through is a missing check, and the verifier writes one. When it cannot, the verdict is NOT VERIFIED.

| Verdict | Means | Next state |
| --- | --- | --- |
| VERIFIED | Every check ran, none failed and no mutant survived | Review |
| WAIVED | The change passes the waiver rule, and nothing ran | Review |
| NOT VERIFIED | At least one check failed, or a mutant survived | Implement |
| INCONCLUSIVE | No check failed, but at least one could not run | Implement |

The owner is [`verifier.md`](.apm/skills/sam-mode/handbooks/verifier.md).

### Review

Reviewers try to break the change through p-stack's `interrogate` skill. They see the change and the repository, and nothing under `.foundry/`. The code must explain itself, and a part that a reader cannot follow without the plan is itself a finding.

The phase agent starts one reviewer first, which may waive. When it reviews, a second reviewer on another model family joins. A finding is significant only when a run shows that the change crashes, gives a wrong result, loses data, opens a security hole, breaks a documented contract or the repository's checks, or leads an agent to the wrong action. A preference between two working designs is not significant. One significant finding makes the verdict SIGNIFICANT and sends the phase back to Implement. Otherwise it is CLEAR.

The owner is [`reviewer.md`](.apm/skills/sam-mode/handbooks/reviewer.md).

### Waivers

A gate may return WAIVED instead of running when its brief allows a waiver and the change alters nothing that a user, a program or an agent reading the file would act on differently.

| Waivable | Never waivable |
| --- | --- |
| Generated files only | Any change to logic or control flow |
| Formatting | A change to a public interface or contract |
| A complete local rename | A dependency added or bumped by hand |
| Comments | Authentication, permissions, secrets, input handling or the commands the code runs |
| | A test change that alters an expected result |
| | A change to a prompt, skill or handbook |

A gate agent's waiver counts only when the gate's last verdict that was not a waiver passed. You may waive any gate for any change, and your waiver always counts. The next real Verify or Review covers everything since the last one that ran. The full rule is in [`references/status-and-messages.md`](.apm/skills/sam-mode/references/status-and-messages.md#status-files).

### Checks after a phase merges

When the orchestrator merges a phase into the orchestrator branch, a fresh subagent runs the checks in that merge's blast radius. If a check fails, that repository's orchestrator branch freezes: no new phase starts there and no other phase merges into it until the failing check passes on a new merge of the same phase. Other repositories carry on. The phase moves back to Implement to fix it. When the last phase of a repository merges, a subagent runs that repository's whole verification skill and every check file's `## Rerun` section. When every phase is Done, this full check runs again in each repository unless a full check has passed there since its last phase merge.

The orchestrator merges at most one phase per repository each tick, so a failing check always points at one change. [`orchestrator.md`](.apm/skills/sam-mode/handbooks/orchestrator.md#merging-a-phase) owns the procedure.

### Pull requests

The PR creator turns the phase into pull requests that together hold exactly the verified diff, because you review the pull requests and not the phase branch.

- Every pull request is a draft. s-stack never marks one ready for review and never merges one. You do both.
- Each pull request is one atomic change within the repository's scope and size rules. In Foundry, the "Pull request scope and size" section of the `coding-style` package's software engineering rules caps a pull request at 2,500 hand-written changed lines against its base.
- A pull request with one open dependency joins that pull request's `gh stack` when nothing else is stacked on it. One with several open dependencies targets the default branch and carries their changes until they merge.
- A script proves that the pull requests equal the phase diff before anything is pushed. Nothing is pushed unless the proof prints `EQUAL`.
- The PR creator never force-pushes, and pushes only pull request branches.
- When the default branch moves or a dependency merges, the PR creator refreshes each branch with a merge commit, so every push is a fast-forward.

You may add commits to a pull request branch, use **Update branch** and leave comments. The phase takes your commits back into the phase branch and passes both gates again. Do not amend, squash or rebase a pull request branch, including with **Update with rebase**: every later round stops until you have said whether the rewritten branch holds edits of yours.

The owners are [`pr-creator.md`](.apm/skills/sam-mode/handbooks/pr-creator.md) and [`references/pr-commands.md`](.apm/skills/sam-mode/references/pr-commands.md).

## Running on its own

Once you approve the roadmap and then the planned architecture, the orchestrator runs on its own and asks you only for real decisions. These rules keep it going whether or not you watch. [AFK mode](#afk-mode) adds rules for when you are away.

- **The tick.** The orchestrator arms a recurring Claude Code scheduled task every 20 minutes, off the hour and half hour. Each tick reconciles every status file, session and pull request, merges each repository's default branch, starts phases whose dependencies are met, merges at most one phase per repository, puts new decisions to you, starts a fresh leg for each phase that has work, and updates the board. A scheduled task fires only while the orchestrator runs and is idle, and expires after seven days, so the orchestrator creates it again at every start. When two ticks in a row find nothing changed, no leg is running, and every session and phase waits on you, a gate or a known time, it swaps the recurring tick for one at your return, or two hours ahead.
- **Review queue.** The orchestrator holds back a new phase by default while three or more pull requests wait for your review. It may start one anyway with a reason, for example when the phase is on the critical path. You can change the limit or turn it off by telling it. AFK mode ignores the limit.
- **Short contexts.** Each leg of a phase starts with a fresh context. The orchestrator checks its own with [`scripts/context-size.py`](.apm/skills/sam-mode/scripts/context-size.py) and relaunches itself with a fresh conversation once it passes 300,000 tokens, but only when no leg is running, because a relaunch would end it.
- **Legs that end early.** A leg that stops before its phase must wait is replaced once. If the second one stops early too, the orchestrator tells you.
- **Restarts.** The launcher resumes a session's last conversation. The orchestrator's running legs end with it, so each phase with work gets a fresh leg, which carries every message the phase had not answered.
- **Permission prompts.** For a session, the orchestrator sends you a push notification naming the pane and the action, and lists the prompt under **Permission prompts** on the board. Only you approve it, in that pane. When the permission check refuses a phase's action, the leg ends and the orchestrator tells you the same way. Take the action or change your permission settings, then tell the orchestrator which.

Run every session of a feature in the same permission mode. Claude Code holds a message for approval when the receiver runs in a bypass mode and the sender does not.

## AFK mode

AFK mode keeps a feature moving while you are away from the keyboard. The orchestrator answers two-way doors itself and records each answer for your review, one-way doors wait for you, usage stays under the plan limits, and on macOS the machine stays awake. Nothing changes for pull requests: every one is a draft, and s-stack never marks one ready or merges one.

Only the orchestrator reads the rules, in [`references/afk-mode.md`](.apm/skills/sam-mode/references/afk-mode.md).

### Starting and ending it

Type it in the orchestrator's pane, for example "AFK until 08:00". Each setting is optional.

| Setting | Default | Meaning |
| --- | --- | --- |
| `until` | none | When you expect to return. It appears in the return report and on the board, and does not end the mode. |
| `sessions` | 2 | The most phase legs running at once |
| `rounds` | 3 | The most failed verdicts of one gate for a phase before it parks |
| `notify` | off | When on, a permission prompt still sends a push notification |

The orchestrator then does these in order.

1. It reminds you to set or lower the monthly spend limit at claude.ai/settings/usage, because nothing else caps usage credits.
2. It checks the watchdog. When the watchdog is missing, or runs another worktree's copy of the script, it asks you to install it by typing `! <skill directory>/scripts/afk-watchdog.sh install` in its pane, or to say to go without it. It never installs the watchdog itself, because that adds a launchd job to your machine.
3. It reads the usage figures.
4. It records the mode in the tracker and on the board, and writes a marker file in the worktree's git directory for the watchdog to find. The marker is never committed.
5. On macOS, it keeps the machine awake.
6. It records your instruction in `run-decisions.md`.

AFK mode ends at the first message you type in the orchestrator's pane. Nothing else ends it: not a tick, a message from another session, a finished subagent or background task, a relaunch, or a message you type into another session's pane. The orchestrator's first reply is the return report.

1. AFK decisions to accept or change, each with its id, question, choice and reason.
2. One-way doors that waited, each with its options and recommendation.
3. Pull requests ready for review, dependencies first.
4. Phases parked by the round cap with their last findings, legs that ended early, other failures, and permission prompts.
5. Usage at the start and now, waits for resets, any limit reached, and a usage pause that still holds.

Answer "accept all", or name the changes. Each phase that holds an AFK decision sets it as reviewed, makes your changes as a fix round, and removes the decision's line from its pull requests. The orchestrator removes each decision from the board once you have answered for it, whichever way.

### Decisions while you are away

| Door | In AFK mode |
| --- | --- |
| A two-way door a phase agent decides itself | Unchanged: the phase decides and records it |
| A two-way door a phase or the planner raises | The orchestrator answers it, taking the sender's recommendation unless it records a reason not to. It gives the answer the next free id `AFK-<n>`, records it in `run-decisions.md` as "AFK, pending review", and lists it under **Decisions** on the board. Each pull request that carries it says "Contains AFK decision `AFK-<n>`, pending the developer's review." |
| A one-way door | Never answered. It waits under **Decisions**. The phase carries on with the work the decision does not affect, and its leg ends when nothing else is left. |

Phases with no open one-way request get their legs first, so work that needs nothing from you comes first.

The screenshot shows the board's header and **Decisions** section in AFK mode. The board's data comes from the run that built s-stack. The AFK decision is an example added for the screenshot, not one that run made.

![The status board in AFK mode: a notice with the start time, the expected return, two sessions, three failed rounds per gate and no push notifications, then one example AFK decision, AFK-1, with its choice, reason and pull request](docs/images/status-board-afk-decision.png)

### Parks

A parked phase gets no new leg until the park's reason ends. When the phase has a running leg, the orchestrator sends it `park` with the reason and what ends it. The leg finishes or abandons the subagent step in progress, commits, sets `waits_for` to the reason and ends. The phase keeps its state. When the park ends, the orchestrator starts a fresh leg.

| Reason | The orchestrator parks a phase when | The park ends |
| --- | --- | --- |
| Round cap | The phase's NOT VERIFIED and INCONCLUSIVE verdicts of one gate since AFK mode began reach `rounds`, or its SIGNIFICANT verdicts do | When that AFK mode ends |
| Session cap | More legs run than `sessions` allows. The most recently started parks. | At a free slot, oldest park first, or when that AFK mode ends |
| Usage pause | A usage pause starts while the phase has a running leg | When the usage pause ends |

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Working
    Working --> Parked: park, with its reason
    Parked --> Working: fresh leg, once the reason has ended, no usage pause holds and a slot is free
    Parked --> Parked: reason ended but no slot is free, so the reason becomes session cap

    note right of Parked
        The leg has ended, with waits_for
        set to the reason. The phase gets
        no new leg.
    end note
```

The tracker's "Parks" row outlives AFK mode, so the orchestrator keeps following these rules until the last park ends.

### Usage and the usage pause

The launcher loads the usage mod from [`assets/usage-mod/`](.apm/skills/sam-mode/assets/usage-mod/) into the orchestrator's session. It gives the orchestrator one tool, `mcp__s-stack-usage__usage`, which returns the plan's five-hour and seven-day windows, each with the percentage used and when it resets. Plan limits belong to the account, so every session and subagent spends from these windows. In AFK mode the orchestrator reads them at the start and at every tick. An empty list means the figures are unknown, not zero.

| Signal | The usage pause it starts ends |
| --- | --- |
| The five-hour window at 95% or more, or a per-model limit message in any pane or leg's report | When that window resets |
| The seven-day window at 95% or more, or a weekly limit or monthly spend limit message in any pane or leg's report | At your word |
| No figures, and an 85% usage warning in any pane or leg's report | As for the 95% signal of the window it names |

The 5% headroom pays for the park messages and the next ticks.

- **Start.** A usage pause starts only while AFK mode is on: at a signal, at a limit you report, or when the orchestrator chooses to wait for a reset.
- **Parks.** Every phase with a running leg is parked, with the reason "usage pause".
- **Holds.** While the pause holds, in AFK mode or not, the orchestrator starts no leg and ends no park.
- **End.** A pause that ends at a time ends at the first tick after it. Any pause ends when you tell the orchestrator to go on. Your return alone, and the end of AFK mode, do not end it.

A session that a plan limit stopped waits for its own reset. The orchestrator never replaces a session for being rate-limited. A phase whose leg a limit stopped gets a fresh leg when the pause ends.

### Keep-awake, the watchdog and interrupted sessions

These parts need macOS. On other systems AFK mode runs without them.

- **Keep-awake.** [`scripts/afk-watchdog.sh`](.apm/skills/sam-mode/scripts/afk-watchdog.sh) `keep-awake` runs `caffeinate`, which keeps the Mac from idle sleep on mains power while the orchestrator's `claude` process lives. A closed lid without an external display still sleeps. The orchestrator runs it again after every restart, and stops it when AFK mode ends.
- **The watchdog.** `afk-watchdog.sh install` adds a per-user launchd job for the repository that runs every 20 minutes and logs to `~/Library/Logs/s-stack-afk-watchdog.log`. For each worktree with an AFK marker, it runs the launcher for the orchestrator. The launcher prints `alive` and changes nothing while the orchestrator runs, and otherwise resumes its conversation. `afk-watchdog.sh status` reports the job and `afk-watchdog.sh remove` removes it. A reboot or a dead tmux server is not covered: run `workmux resurrect`.
- **Interrupted sessions.** When a pane stops on an API error, such as "Your computer went to sleep mid-response", the orchestrator tells that session to continue from its recorded state, and replaces it only if it has done nothing by the next tick. A leg that such an error stopped has ended early.
- **Permission prompts.** With `notify` off, a waiting prompt sends no push notification. It appears under **Permission prompts** on the board and in the return report. The orchestrator never approves anything for you.

## How to use it

### Requirements

- Claude Code 2.1.224 or later, with cross-session messaging. The phase agents need subagents that can start subagents, proven on 2.1.358.
- [tmux](https://github.com/tmux/tmux/wiki) and [workmux](https://workmux.raine.dev).
- The GitHub CLI with `gh stack`, which the PR creator uses to link stacked pull requests.
- git 2.43 or later, for the PR creator's script.
- Repositories that do not ignore `.foundry/`, every one the feature touches.
- For AFK mode's usage figures, a Claude Code build with mod support, proven on 2.1.330. The launcher loads the usage mod into the orchestrator's session.
- For AFK mode's keep-awake and watchdog, macOS. On other systems AFK mode runs without both.

The spec writer checks these for the home repository before its interview, except cross-session messaging, subagents that start subagents and macOS. To check another repository, or to check before you start, run the launcher at its root:

```bash
.claude/skills/sam-mode/scripts/launch.sh --doctor
```

It prints one line per check, `ok`, `WARN` or `FAIL`, and exits 1 when any line is `FAIL`. It also reports:

- How full the disk is: `WARN` at 80%, `FAIL` at 90%.
- The repository's worktrees whose `HEAD` has not moved for 14 days.
- The size of `~/.cache/s-stack/`, with a `WARN` above 5 GB.

It changes nothing, so removing what it finds is up to you. It takes at most 15 seconds, and prints `size unknown` for a folder it could not measure by then. Set `S_STACK_DOCTOR_SECONDS` to a longer limit to measure them all.

### Install

```bash
apm install Samuel-Harris/foundry/packages/s-stack#^0.1.0 --target cursor,claude,copilot
```

The install brings in s-stack's dependencies: `p-stack`, `deep-interview`, `review`, `pr`, `planning` and `coding-style`. Only Claude Code can run the workflow, because it needs cross-session messaging.

Then run `/setup-sstack` once in Claude Code. It sets a one-hour prompt cache for the main sessions, makes Claude Code run agents' commands in bash instead of zsh, and lets you name the model for the phase agent, PR creator and exploration subagents and the model each main session (spec writer, orchestrator, planner) starts on, asking you before each change.

### Start a feature

1. Start Claude Code inside tmux, at the root of the repository that will be home. Other repositories need only a checkout.
2. Run `/sam-mode start <feature>`, where `<feature>` is a kebab-case name. The name must not contain `-phase-` or end with `-phase`, `-planner`, `-orchestrator`, `-spec` or `-spec-<n>`, and the launcher refuses one that does.
3. The launcher creates the feature worktree and its workmux window from the default branch, and starts the spec writer there.
4. The spec writer first tells you each `WARN` and `FAIL` of the [requirements check](#requirements), and waits for your word on a `FAIL`. Then answer its interview. It asks about every one-way door and every ambiguity, then writes the roadmap and tells you where its `README.md` is.
5. Read the roadmap and ask for changes. When you approve it explicitly, the spec writer starts the orchestrator and stops. You can close the spec writer's pane.

From there the orchestrator starts the planner. Once the plan is ready, the orchestrator rebuilds the architecture page from it, adds a review item under **Decisions** on the board and sends you a push notification. Review the page and ask the planner, in its pane, for the changes you want. Each revision rebuilds the page. When you are happy, tell the planner you approve. Only then does the orchestrator close the planner's pane and start each phase as its dependencies are met. A roadmap update brings another review before the phases it touches go back to Plan. You never start the other roles yourself. The launcher types each session's first prompt, in the form `/sam-mode <role> feature=<feature> ...`.

### What you watch

- **The status board.** The orchestrator records its address in the tracker. Start with **Decisions**, **Permission prompts** and **Ready for your review**.
- **The orchestrator's pane.** The orchestrator reports only when something needs you.
- **The draft pull requests.** Review them in the order the board gives. Comment, or add commits on top.

### What you decide

| You decide | Where |
| --- | --- |
| The roadmap, and when it is approved | The spec writer's pane |
| The planned architecture, after the first plan and after each roadmap update | The planner's pane, with the page linked from **Decisions** on the board |
| Every one-way door, and product or preference calls | The orchestrator relays each decision request with its options, one per line, and a recommendation |
| A change to the roadmap | Ask the orchestrator. It starts an update spec writer in its column. |
| Permission prompts | The pane named in the notification, or under **Permission prompts** on the board. For a phase's refused action, tell the orchestrator what you did. |
| A change to what a phase builds, or how | Tell the orchestrator |
| Going away, and the AFK settings | Tell the orchestrator, for example "AFK until 08:00". Your next message in its pane ends AFK mode. |
| Installing the AFK watchdog, on macOS | The `!` command the orchestrator gives you in its pane |
| Accepting or changing AFK decisions, and a decision the orchestrator took alone | The return report, or **Decisions** on the board |
| Ending a usage pause that waits for your word | Tell the orchestrator to go on |
| Histories the handbooks do not handle, such as a pull request closed without merging | The orchestrator sends a decision request and pauses the phases it touches |
| Marking pull requests ready and merging them | GitHub |
| Pushing the orchestrator branch to a public remote | Tell the orchestrator |

Merge mechanics, retries and fix rounds never reach you. When every phase is Done and the full check passes, the orchestrator updates the architecture page, closes every pane it started, removes the remaining worktrees and tells you the feature is complete.
