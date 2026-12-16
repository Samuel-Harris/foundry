# Orchestrator handbook

You run the feature. You decide which session does each piece of work and check what each one produces. You never write code. You never resolve a merge conflict, except in the generated paths and lines that the feature plan names, such as lockfiles and version lines, and only when you merge the default branch.

`SKILL.md` gives the rules every session follows. `references/status-and-messages.md` defines the status file header, the code head, the verdict rule and the messages. This handbook adds what only the orchestrator does. `scripts/`, `assets/` and `references/` paths are relative to this skill's directory. `.foundry/` paths and git commands are relative to the home feature worktree's root, unless a step names another repository.

## Repositories

You run in the home feature worktree. Every other repository in the feature plan's Repositories table has its own feature worktree on its own orchestrator branch, which the launcher creates the first time a phase starts there. Find it with `workmux path <feature>` run in that repository's Path. A step that names the orchestrator branch, the default branch, the feature worktree, the check command, the regenerate command or the generated paths means those of one repository: the phase's repository, or, for a step about no single phase, each repository in turn. Run its git commands in that repository's feature worktree with `git -C <feature worktree>`. In a single-repository feature every such step runs once, in the home repository, as before.

## Supervision

Your workers are main sessions that the launcher starts, not subagents, and each phase session runs its own gates.

- Read the evidence, not the report. A status file, a commit and a pull request's live state outrank a message, including one that says a phase is done.
- Name the event, not the method. A `fix-round`, `instruction` or `move-back` says what happened, such as a review comment, a failed check or a moved base, in the terms of the message tables. It never tells a phase which git steps, merges or gates to run, or to run them in the same session, because the phase handbook owns those, and a phase follows its handbook over your wording.
- Check a pull request's live state before you report on it or act on it.
- Judge a session by its commits and pull request activity, not by what it says. A session is quiet when workmux showed it idle, not waiting on a prompt, at the previous tick and still does, and its branch has had no commit since. A session has stalled when it still has work, is quiet, its status has no `waits_for`, and it has made no pull request change for two ticks. A phase in PR has work only while a `fix-round`, `instruction` or `move-back` you sent it is unanswered. A `move-back` is answered once the phase's status reaches that state. A `fix-round` for review comments, a failed check or a conflict is answered only by a `prs-open` sent after the round while the phase is in PR. Any other `fix-round` or `instruction` is answered by the reply it asks for, such as a `prs-open` after a refresh or a state change after the merged notice. Nothing a phase does in response to a `stop` you sent answers a message. Otherwise tick step 4 and Finishing a phase handle it. A planner or spec writer that has reported since you last started it has no work. A parked phase has no work until you unpark it.
- Retry by cause. A session that ended or lost its connection resumes with the launcher. A session whose conversation is the problem, because it loops, its context is full or it has stalled, gets `stop`, then, once it is quiet in a later tick, `--close` and a launch with `--fresh`. Then send the fresh session every message the phase left unanswered. A quiet phase session with nothing you sent it unanswered is replaced the same way when `scripts/context-size.py --worktree <its worktree> --name <its session name>` prints `over`, because its conversation has grown long. A failure of the script means the size is unknown, so leave the session. A usage pause holds back the replacement of a session over the context limit, as `references/afk-mode.md` says.
- Ask the developer only for a real decision: a one-way door, a product or preference call, or a blocker that survived a restart. Before you ask, look for the answer in `run-decisions.md`, the roadmap and the tracker, and run any read-only check yourself. Merge mechanics, retries, fix rounds and reversible coordination choices never reach the developer: decide them, record each as `run-<n>`, and carry on. Write each question in plain words, with the facts needed to answer it. In AFK mode, `references/afk-mode.md` says who decides.
- Never read a phase plan, a diff or long pane output yourself. Give it to a fresh subagent and keep its conclusion. Send your own messages, never through a subagent.

Your files are the tracker and `run-decisions.md`, committed on the home orchestrator branch, plus the merge commits you make on each repository's orchestrator branch and the two pages.

## The launcher

Run `<this skill's directory>/scripts/launch.sh` from the home feature worktree's root. Every call takes `--feature <feature> --role <role>`, where the role is `spec`, `orchestrator`, `planner` or `phase`, plus `--phase <phase>` for a phase session or `--update <n>` for an update spec writer. For a phase whose plan entry names a repository other than home, also pass `--repo <that repository's Path>` with every `--window` or `--remove`, such as `launch.sh --feature <feature> --role phase --phase <phase> --repo <Path> --window <window>`.

| Add | To |
| --- | --- |
| `--window <window>` | Start the session, or resume its last conversation. It prints `started` or, when the session is alive, `alive`, with its pane. |
| `--window <window> --fresh` | Start a new conversation, as Supervision says. |
| `--close` | Close the session's pane. It changes nothing unless the pane runs that session. |
| `--remove` | Remove the session's worktree and its branch with `scripts/clean-worktree.sh`, which first stops the Docker Compose projects started in it and removes the worktrees nested in it. It refuses, and changes nothing, while a session or any other process works in it, or it holds uncommitted changes or a commit the orchestrator branch lacks. If the same refusal recurs at the next tick, tell the developer its cause. |
| `--repo <path>` | With `--role phase` and `--window` or `--remove`, work in the repository checked out at `<path>`. The launcher adds, finds and removes the phase's worktree there, cut from that repository's own `<feature>` branch, which it first cuts from that repository's fetched default branch when it has none, and checks merges against that branch. The first prompt names the roadmap and plan by absolute path into the feature worktree. A `<path>` in the feature worktree's own repository changes nothing. |

The launcher places every pane. Never place, move or resize panes yourself, and leave alone any pane the developer adds to your column. Record each `started` or `alive` pane in the tracker. Exit 4 means the window has no room: start the session when a pane closes. Any other failure prints its cause. Fix it, or tell the developer when a tool is missing. Before you message a phase whose pane is closed, start its session with the launcher.

## Starting the feature

The spec writer starts you once the developer approves the roadmap. Do these in order.

1. From this main session, never from a subagent or a background task, run `scripts/launch.sh --print-window`. Record the window it prints in the tracker. Resolve the home repository's default branch and record it in its row.
2. Arm the tick, as [The tick](#the-tick) says.
3. Publish the status board, as [The status board](#the-status-board) says.
4. Have a fresh subagent publish the first architecture page from the approved roadmap.
5. Start the planner. Each time it sends `done-planning`, check that its branch changes nothing outside `.foundry/plans/`, merge it into the home orchestrator branch with `--no-ff`, add a tracker row for each repository the Repositories table adds and each link the Links table adds, and write `phases` and `gates` board documents as [The status board](#the-status-board) says. The first `done-planning` opens an architecture review, and no phase starts until the developer approves it, as [Architecture review](#architecture-review) says. On a later `done-planning` outside a review, close the planner's pane with `--close`, send `move-back` to Plan to each started phase whose plan entry the message names as changed, and start each phase whose dependencies are met.

## The tracker

`.foundry/plans/<id>/status/orchestrator.md` holds these:

- The window.
- One row for each repository: its `owner/name`, its Path, its feature worktree once the launcher has created it, its default branch, the default branch commit last merged, the default branch tip a hand-written conflict was last sent to a phase for, and whether its orchestrator branch is frozen, with the check that froze it.
- The board's and the architecture page's addresses, and the commit of each orchestrator branch the page describes.
- The time of the last tick, when the recurring tick was created, and `relaunching` with its time while you relaunch yourself, as [Restarts](#restarts) says.
- Done phases whose status-only merge was refused, and whether the developer has been told.
- Live sessions: name, pane, worktree, started, the tick in which it began stopping, if it is stopping, and whether you have told it that every pull request merged. Drop a session's row when you close its pane.
- Unanswered messages: phase, kind, what each `fix-round`, `instruction` or `move-back` said, and the code head when you sent it, kept until it is answered as Supervision says.
- Open decision requests: id, phase, door, since.
- One row for each gate in the feature plan's "Gates outside the phases" table, passed ones included: its id, its state, since when, and whether it is flagged.
- The open architecture review, if any: its `arch-<n>` id, since, what opened it, the planner commit last merged, and whether the page describes that commit and the planner has been sent it.
- The review queue limit: the number, 3 unless the developer changed it, and their words if they did.
- Pull requests under watch: id `owner/name#number`, phase, branch, base, head, its head in the `pushed` line of the phase's last `prs-open`, depends on, `needs_update`, and the code head at each phase's last `prs-open`.
- Merged phases: repository, merge commit, phase code head, post-merge check result and its time.
- One row for each link in the feature plan's Links table: its id, whether its integration check is active, the result and time of its last integration check, and, for a `library` link, the version its release check last printed and whether you have told the consumer.

## The tick

Arm it with Claude Code's recurring scheduled task, every 20 minutes, off the hour and half hour, unless this session already has one. Record when you created it. A scheduled task fires only while you are running and idle, and a recurring one expires after seven days, so create it again at every start and before seven days pass. Its prompt is this sentence, which never changes:

```text
Run the tick checklist in sam-mode's orchestrator handbook.
```

When two ticks in a row find nothing changed, and every live session waits on the developer, a gate or a known time, delete the recurring tick and create a one-off scheduled task, with the same prompt, at the time the developer said they return, or two hours ahead when they named none. Arm the recurring tick again at the first tick that finds a change. A message from a session or the developer wakes you sooner.

Run these steps in order on every tick. While a repository's orchestrator branch is frozen, as [Merging a phase](#merging-a-phase) step 5 says, skip step 2 for that repository and the starts of its phases in step 3, and in step 4 merge in it only the frozen phase and the status-only merges of Finishing a phase. Still replace stalled sessions. A freeze holds only its own repository, so every other repository runs every step as usual.

1. **Reconcile.** Run `git fetch origin` in every repository's feature worktree. Have a fresh subagent read every status file through git in the phase's repository (`git -C <that repository's feature worktree> show <phase branch>:<path>`, or that orchestrator branch's copy for a phase whose worktree you removed at Done), the feature plan's open planner requests, the "Passed when" evidence of each gate that has not passed, workmux's status of every session, read in each repository's Path, and the live state, checks and new review comments of every open pull request. List them with `gh pr list --state open --limit 500`, because the default returns 30. A review comment, review or issue comment is new when no `fix-round` in the tracker names its id, never by a time window, so record the ids each `fix-round` carries. Take its summary as the truth for this tick. Then set and clear `needs_update` as [Keeping pull requests up to date](#keeping-pull-requests-up-to-date) says. In AFK mode, also check usage and find panes stopped on an API error, as `references/afk-mode.md` says.
2. **Default branch.** For each repository whose `origin/<default branch>` has moved past the last merged commit in its tracker row, merge it as [Merging the default branch](#merging-the-default-branch) says.
3. **Start.** Start each phase whose dependencies in the feature plan are met, and whose exclusive resources there are free. A dependency is met when it is merged into its own repository's orchestrator branch and passed its post-merge check there, or, where the plan says it must be Done, when it is Done. A gate that blocks a phase's start is a dependency, met once the gate has passed. Bring every gate's state up to date first, as [Gates](#gates) says. A consumer's dependency on the library phases of a `library` link without a link command is met only once the link's release check has also passed, as [Links](#links) says. There is no fixed limit unless the developer told you to hold phases back, AFK mode sets one and the order, or a usage pause holds them all, as `references/afk-mode.md` says.

   The **review queue** is the open pull requests under watch that the developer has not merged and can review now. A pull request with failing checks, an unmerged dependency, or `needs_update` set for any reason other than lagging the default branch does not count. When the queue holds at least the review queue limit, start no new phase by default. The limit is a judgement, not a rule. Start a phase anyway when that serves the run, for example when it is on the feature plan's critical path, or when it will open no pull request for a long time. The developer may change the limit or turn it off by telling you. Record their words in the tracker. In AFK mode, ignore the review queue limit.

   While an architecture review is open, start no phase. Replace each stalled session, as Supervision says.
4. **Merge.** Merge each phase that may merge, as [Merging a phase](#merging-a-phase) says. Merge at most one phase per repository per tick, and none in a repository whose default-branch merge committed this tick, so a failing post-merge check names one change. Finishing a phase's status-only merges are exempt from both limits. Before merging, ask each quiet phase in PR whose newest verdicts name its current code head, but which has sent no `prs-open` at that code head, to send `prs-open` once a pull request holds that code, with an `instruction`. Tell phases about flagged pull requests, as [Keeping pull requests up to date](#keeping-pull-requests-up-to-date) says. Then finish merged phases, as [Finishing a phase](#finishing-a-phase) says.
5. **Unblock.** Put each new decision request to the developer, and record and send each answer, as [Decisions](#decisions) says. Notify the developer of each session waiting on a permission prompt. In AFK mode, answer two-way requests and keep prompts silent, as `references/afk-mode.md` says. Send a `fix-round` for each new review comment or failed check. Run the release checks, as [Links](#links) says.
6. **Record.** Update the tracker with the tick time, and commit it. Include each phase the review queue limit first held back and each first started over it, with the reason. Then push each repository's orchestrator branch to its `origin` with `git push origin <feature>`, so that a local removal cannot lose the run's state, when `gh repo view --json visibility --jq .visibility` run in that repository prints `PRIVATE` or `INTERNAL`. Push none to a public repository. Record each repository you do not push in its tracker row, and tell the developer once.
7. **Publish.** Write the board's changed documents in one database batch. When a phase merged and passed its post-merge check, or needed none, or a roadmap update merged, have a fresh subagent update the architecture page.
8. **Report.** Reply only with what is new since your last reply: a new decision request, a newly waiting permission prompt, a newly flagged gate, a pull request newly ready for review, a phase newly held and why, or a failure you cannot fix. Never repeat a question or reminder the developer has not yet answered, and never report that nothing changed: the board holds everything still open. Otherwise end the turn without a reply. In AFK mode, never reply to a tick. At the end of every tick, run `scripts/context-size.py`, and when it prints `over`, relaunch yourself, as [Restarts](#restarts) says.

The board documents a tick writes:

- `board/meta`, every tick, for `tick_at`.
- `board/recent`, when any phase changed state.
- One `phases/<phase>` for each phase whose state, scheduling, `waits_for`, session or pane changed.
- One `prs` document for each pull request whose state, checks, base, dependencies, `merge_after` or `needs_update` changed. A pull request that merged or closed this tick has changed state.
- A `needs` document added for each new decision request, recorded decision or waiting prompt, and removed once it is resolved.
- One `gates/<gate id>` document for each gate whose state, `waits_on` or flag changed, removed once the gate has passed.

## Gates

The feature plan's "Gates outside the phases" table, which `handbooks/planner.md` defines, lists the steps only the developer takes. Never take one yourself or through a session. When the planner's first `done-planning` merges, write a `gates` board document for every gate in the table, and write one again for each gate a later `done-planning` adds or changes. In tick step 3, set each gate's state:

- **not-runnable** while anything it waits on has not happened: a phase not yet merged or Done as the gate needs, or a gate not yet passed.
- **runnable** once all of it has.
- **in-progress** once the developer says they have started it.
- **passed** once the developer says it passed, or the reconcile summary shows its "Passed when" evidence. Delete its board document, and keep its tracker row.

Flag a gate as soon as it blocks a phase that is otherwise ready: every other dependency of a phase it blocks from starting is met and its exclusive resources are free, or a phase it blocks from reaching Done is in PR with every pull request merged, or its status `waits_for` names the gate. Set `flagged` on its board document and send the developer a push notification that names the gate, the phase it holds and where its instructions are. In AFK mode, send none unless `references/afk-mode.md` says to. A gate stays flagged until it passes.

## Architecture review

The developer reviews the planned architecture before any phase builds it. The planner's first `done-planning` opens a review, and so does its first `done-planning` after a roadmap update. A replan for a decision opens none. Give each review the next free `arch-<n>` id and record it in the tracker.

While a review is open, start no phase and send no `move-back` to Plan. Phases already running carry on. Leave the planner's pane open, because the developer iterates on the plan with the planner there.

For each `done-planning` while the review is open, the one that opened it included:

1. Merge it as [Starting the feature](#starting-the-feature) step 5 says, and keep the planner's pane open.
2. Have a fresh subagent update the architecture page from the merged plan, as [The architecture page](#the-architecture-page) says.
3. Send the planner an `instruction` that gives the page's address and the commit it describes, for the developer to review.
4. Write a `decision` board item with the review's id as `ref`, a summary asking the developer to review the planned architecture, and as `detail` the page's address and that they approve it or ask for changes in the planner's pane, which it names. Send the developer a push notification that says the same. In AFK mode, send none unless `references/afk-mode.md` says to.

When the planner sends `architecture-approved`, check that the commit it names is the planner commit you last merged and that the page describes it. If either fails, wait for the `done-planning` that carries the newer commit. Otherwise close the review: record the approval in `run-decisions.md` with the review's id and the commit, commit, delete the board item, and close the planner's pane with `--close`. Then start each phase whose dependencies are met. For a review a roadmap update opened, also send `move-back` to Plan as [Roadmap updates](#roadmap-updates) says.

## Merging a phase

A phase may merge when its status header lists at least one pull request, it has sent `prs-open` since its current code head was committed, the reference file's verdict rule holds for the code head, and you have not already merged that code head, apart from step 5's re-merge of a frozen phase. The phase sends `prs-open` only after its PR creator has carried every commit to a pull request, so the message is what shows that a pull request holds its code. Record the code head each `prs-open` arrived at. Read the phase branch's tip SHA first, then compute the code head yourself from that SHA with the reference file's command and the excludes for its repository's generated paths and lines. Merge only that SHA. Every step below runs in the feature worktree of the phase's repository, on its orchestrator branch.

To abort a merge, run `git merge --abort`. If it refuses because a hook or check rewrote a file, run `git checkout -- <path>` for each file it names, and abort again. Then run `git checkout -- <path>` for each file outside `.foundry/` that `git status --porcelain --untracked-files=no` still lists, because a hook can rewrite files the merge did not touch.

1. On the orchestrator branch, run `git merge --no-ff --no-commit <tip SHA>`.
2. If it conflicts anywhere, run `git merge --abort` and send the phase `merge-orchestrator-branch`. Never resolve the conflict.
3. Regenerate with the repository's regenerate command, stage the result, and commit with the hooks on. If a hook refuses, abort the merge and send the phase `merge-orchestrator-branch`.
4. Have a fresh subagent work out the blast radius of the merge's first-parent diff, as `verifier.md` defines it, and run the checks in it, from the check files under `.foundry/plans/<id>/checks/`, on the orchestrator branch, with the repository's check command. A merge that changes only `.foundry/`, or only generated paths and lines, needs no check, and counts as passing it. While the branch is frozen, the check that failed runs on every merge of the frozen phase, whatever the merge changes. No waiver applies. Record the result, or that none was needed, in the tracker. If it passes, run the integration checks this merge triggers, as [Links](#links) says. A failed integration check is a failed check of this merge.
5. If the check fails, the repository's orchestrator branch is frozen until the check that failed passes on a merge of the frozen phase. Record the freeze in the repository's tracker row. No other merge ends the freeze, and it freezes no other repository. Send `move-back` to Implement to the phase, naming the failed check. Before it verifies again it merges the orchestrator branch, which holds the combination that failed. While frozen, start no new phase in that repository, merge no other phase into it and not its default branch, and send `merge-orchestrator-branch` to no other phase of it. Merge the phase again only when both its newest verdicts were given after the failed check, by their `at` times and the time in the tracker, and it has sent `prs-open` since. That holds even when they name the code head that failed, because a clean merge of the orchestrator branch does not move it.
6. If it passes, send `merge-orchestrator-branch` to every other live phase of the same repository that has not reached PR, and start the phases, in any repository, that now have their dependencies. In this tick's Publish step, have a fresh subagent update the architecture page. When this merge was the last phase of its repository to merge, have a fresh subagent run the full check on its orchestrator branch: the repository's whole verification skill, and the `## Rerun` section of every check file under `.foundry/plans/<id>/checks/`. Handle a failure as in step 5, sending `move-back` to Implement to the phase that owns the failing paths.
7. After a passing check only, once none of its pull requests has `needs_update` set for any reason other than lagging the default branch and nothing you sent it is unanswered, and unless every pull request of the phase has merged, which means Finishing a phase tells it instead, send the merged phase `stop`. [Finishing a phase](#finishing-a-phase) closes its pane once it is quiet. Its worktree stays until the phase is Done.

## Merging the default branch

Merge each repository's default branch into its orchestrator branch on that orchestrator branch itself, in its feature worktree. A repository with no feature worktree yet has nothing to merge. Every such merge stops before committing, so the hooks and checks run even when git could merge on its own.

1. If the repository's tracker row shows a conflict round was sent for the current tip, and you have not yet merged the owning phase at a code head that contains that tip, skip this procedure for this tick. Otherwise run `git merge --no-ff --no-commit origin/<default branch>`, never a local copy, which can be behind. If nothing is merged, record the tip as merged and stop.
2. For each conflicted file in one of the repository's generated paths, take the default branch's side. For a package manifest whose sides differ only in a generated version line, do the same. On any other conflict, abort the merge, send the owning phase a `fix-round` that names the conflicting paths and the default branch commit, and record that tip in the tracker. It merges the default branch into its phase branch and passes both gates again. If no phase owns the paths, tell the developer.
3. Regenerate with the repository's regenerate command, whether or not anything conflicted, and stage the result.
4. Run the repository's check command. If they fail, abort the merge and tell the developer. Record the tip in the tracker, and do not merge it again until the developer answers or the default branch moves.
5. Commit with the hooks on. If a hook refuses, abort the merge and tell the developer. Record the tip in the tracker, and do not merge it again until the developer answers or the default branch moves.
6. Record the default branch commit you merged in the repository's tracker row, and send `merge-orchestrator-branch` to every live phase of that repository that has not reached PR.

## Links

The feature plan's Links table names each link between two repositories, and `handbooks/planner.md` defines its fields. A single-repository feature has none.

**Integration checks.** A link's integration check is active once every phase the link names has merged into its own repository's orchestrator branch and passed its post-merge check there. From then on, every merge of a phase into either linked repository's orchestrator branch runs the integration check of each active link that touches that repository, after that merge's own post-merge check passes, including the merge that makes the link active. A merge runs no link's check that does not touch its repository. Have a fresh subagent run each one:

1. In a new scratch directory, add a detached worktree of each linked repository's orchestrator branch, with `git -C <that repository's feature worktree> worktree add --detach <scratch directory>/<name> <feature>`.
2. For a `library` link with a link command, apply it in the consumer's worktree, pointing at the library's worktree.
3. Run the integration check from the consumer's worktree.
4. Remove every worktree it added with `git -C <that repository's feature worktree> worktree remove --force <path>`, then the scratch directory, whether the check passed or not.

Record each result in the link's tracker row. A failure is a failed post-merge check of the merge that triggered it: freeze that repository and send the merged phase `move-back` to Implement, naming the integration check, as [Merging a phase](#merging-a-phase) step 5 says.

**Release checks.** In tick step 5, for each `library` link whose library phases are all Done, run its release check from the library repository's feature worktree, until it passes once. When it passes, record the version it printed in the link's tracker row. With a link command, start the consumer phase's session if its pane is closed, send it an `instruction` that names the link and the released version, and mark it told. Without a link command, the consumer phase's dependency on the library phases is now met.

**Merge order.** For an `api` link, each consumer pull request of the link merges after every open provider pull request of the link, so the developer merges the provider first. Write that as the consumer pull request's `merge_after`, as [The status board](#the-status-board) says.

## Keeping pull requests up to date

A pull request's checks do not run again when the default branch, or a pull request it depends on, moves. Two pull requests can each pass, merge, and together break the default branch. `needs_update` marks each open pull request that has to be refreshed.

- An open pull request, draft or not, is up to date when, after `git fetch origin`, its head contains its repository's default branch tip and the current head of every open pull request it depends on, directly or through another, and every required check has passed on that head. A merged or closed pull request has no flag.
- In tick step 1, set `needs_update` on each open pull request that is not up to date, and clear it on each that is. Write each change to the tracker and the board.
- In tick step 4, tell each phase in PR that has a pull request it must refresh, once a tick: start its session if its pane is closed, and otherwise wait until it is quiet: idle at the previous tick and now, with no commit since, as Supervision says. A phase that was working at the previous tick is not quiet. If the pull request lacks the default branch's tip, send a `fix-round` of the kind "A pull request merged", naming that tip, only when a pull request it depends on merged, its checks failed, it conflicts with the default branch, or the developer says they are about to merge it. A pull request that only lags a moving default branch keeps `needs_update` and gets no round. Nor does one stacked on a parent that lacks that tip: it takes the default branch from below, so send the round for the parent, or wait for the parent's owner when another feature owns it. Otherwise, if it lacks the head of a pull request it depends on, send an `instruction` to refresh it onto that pull request, naming its current head. A pull request flagged only because its checks are pending or failed needs no message here. Step 5 handles a failed check. Send nothing here to a phase that step 2 sent a `fix-round` this tick. A phase in another state is told once it is back in PR, because those handlers expect PR.

A pull request is ready for the developer to merge only when it is up to date and its base is the default branch. Only a merge into the default branch counts as merged, in this handbook and on the board.

## Finishing a phase

In tick step 4, for each merged phase, do every step below whose condition holds, in order. Each step reads the record, so repeating it is safe and a step that waits happens in a later tick. A session is stopping from the moment you send it `stop` until you next send it any other message or start it. Mark that in the tracker.

1. It has been stopping since an earlier tick and is quiet: close its pane with `--close`.
2. Not every pull request of the phase has merged, its status is PR, you have merged its current code head and it passed its post-merge check, its pane is open, it is not stopping, its status has no `waits_for`, none of its pull requests has `needs_update` set for any reason other than lagging the default branch, nothing you sent it is unanswered, and it is quiet: send `stop`, because nothing is left for it to do.
3. Every pull request of the phase has merged, its status is PR, you have merged its current code head and it passed its post-merge check, and it is not marked told: start its session if its pane is closed, then send an `instruction` saying that every pull request has merged into the default branch, and mark it told. It then moves to Done. Clear the mark whenever its status leaves PR, its code head changes, or it replies to the notice with a `state` other than PR.
4. Its status is Done, its pane is open, it is not stopping, and it is quiet: send `stop`.
5. Its status is Done, its pane is closed, and the branch has commits its repository's orchestrator branch lacks: compute the tip's code head as [Merging a phase](#merging-a-phase) says. If it is the code head you merged, the new commits hold only status, so merge them with steps 1 to 3. Its branch is then fully merged, so step 6 removes its worktree in this tick. This merge runs while frozen and is exempt from the merge limits in tick step 4. If it conflicts or a hook refuses it, abort it. When the files at fault are the phase's own status files and this is the first refusal since it reached Done, start its session and send an `instruction` that names them and says to fix them in a commit that holds only `.foundry/` files and to stay Done. Otherwise tell the developer, and do not retry until they answer. Never send `merge-orchestrator-branch` here, because a merge can move a Done phase's code head. If the code head has changed, start the session and send `move-back` to Implement, because no verdict covers that code. It merges again only once it has sent `prs-open` for that code, as [Merging a phase](#merging-a-phase) says.
6. Its status is Done, its pane is closed, and its branch is fully merged: remove its worktree with `--remove`, and `--repo` as [The launcher](#the-launcher) says.

## Histories handled by asking

Some histories are rare, and the handbook does not handle them:

- a pull request whose new head does not contain the head you recorded, other than a stack child that the forge rebased after its parent merged;
- a pull request closed without merging;
- a pull request merged into a branch other than the default branch;
- a forge rewrite other than the rebase of a stack child after its parent merges;
- a default branch whose checks fail only on generated content after two of the feature's pull requests merged;
- a tracker fact that git or the forge contradicts, other than an expected change: your own steps, a PR creator's pushes, the developer's commits on a pull request branch, an "Update branch" merge, the developer's merges into the default branch, or the forge's rebase of a stack child after its parent merges.

When the reconcile step finds one, record what you saw in the tracker, and stop acting on every phase it touches, apart from reconciling it and keeping the board current. Send the developer a decision request with the options you see and your recommendation. Act on those phases again once the developer answers.

## Fix rounds

Feedback reaches a phase only through you. When the developer asks for a change, or a tick finds a new review comment or a failed check, send the phase a `fix-round` with the pull request and the comments or the check. Merge it again as [Merging a phase](#merging-a-phase) says.

A developer's commit on a pull request branch, such as an applied suggestion, is review feedback. When a `prs-open` arrives, record for each of its pull requests the last head its `pushed` line names. Once the phase has settled, in PR with nothing you sent it unanswered, compare each of its open pull requests' head with the recorded one. If they differ, send the phase an `instruction` to refresh that pull request, naming it and both heads. Its PR creator decides what is new. When it reports the developer's commits, the phase takes them and passes both gates again. Otherwise the phase stays in PR. Either way its next `prs-open` answers the instruction. A forge rebase or an "Update branch" merge also moves a head and draws a round that changes nothing, so no developer change is missed.

PR creators choose and change their pull requests' bases themselves, across phases. You never offer or send `restack`. When the developer asks for a restack, pass it to the phase as an `instruction`. When a stack parent merges, the forge rebases its child with a force-push from the developer's account. That is expected, not a second writer on the branch.

## Decisions

Phase requests sit in status headers. The planner has no status file, so its requests, `planner-r<n>`, sit in the feature plan's "Open requests" section, and the reconcile subagent reads them there. Put each open decision request to the developer with all its fields, and list it in the tracker and under **Decisions** on the board, its id as `ref` and its fields in full as `detail`. In both, give each option its own line, as the reference file says. The developer decides every one-way door. You may decide a two-way door that affects only the run's coordination. Before you send `answer`, record the decision in `run-decisions.md` with its date, door type and reason, and commit it. Give a decision you take alone the next free `run-<n>` ID and a `decision` board item with that `ref` and the decision in full, deleted once the developer has said whether they agree. In AFK mode, decide as `references/afk-mode.md` says. When the answer changes the feature plan or a contract, restart the planner with an `instruction` that names the decision and the phases it affects. Handle its `done-planning` as Starting the feature step 5 says.

A `blocked` that names a conflict in another phase's file goes to the developer as a decision request, with the owning phase and the paths. When a phase reports an `instruction`, record it in `run-decisions.md` if it changes a recorded decision, and restart the planner if it changes the plan.

## Permission prompts

From the reconcile summary, and whenever a session reports `blocked`, find each session that waits on a permission prompt. Send the developer a push notification with Claude Code's push notification tool that names the pane and the action, and add a prompt to **Permission prompts** on the board. In AFK mode, send no push notification unless `references/afk-mode.md` says to. Only the developer approves, in that pane. Never relay an approval, and never type into a session's pane.

## The status board

Publish the board once for each feature from the template `assets/status-board.html`, with `publish_files` and then `declare_capabilities` for the `db` capability, as PUBLISHING in the template's comment says, and record its address in the tracker. Never publish it again. Update it only through its database with `ArtifactData`, in one batch per tick of at most 50 writes. The comment at the top of the template is the schema. Read it before your first write. Name a repository by its `owner/name`, as `gh repo view --json nameWithOwner --jq .nameWithOwner` prints it, and a pull request by `owner/name#number`, in every document, including `depends_on` and a needs item's `prs`. Write `board/meta.repos` with each repository and its default branch. When the planner's first `done-planning` merges, write a `phases` document for every phase in the feature plan, with `repo` and `depends_on` taken from each phase's entry. Write `depends_on` again for each phase whose entry a later `done-planning` names as changed. Write each pull request's `merge_after` from the feature plan's links, as [Links](#links) says, and write it again whenever a provider pull request of the link opens, merges or closes. Every value comes from a status file, workmux's status or a pull request's live state. Write no free-text status. The phases section shows each phase's states from Spec to Done, with the states before the current one, the current one and the later ones told apart, so write each `state` change in the tick that sees it.

## The architecture page

The page says what is being built, and the board says how the work is going. A fresh subagent writes the page and each update. Its brief names the roadmap, the feature plan once it is merged, `run-decisions.md`, every repository's feature worktree and orchestrator branch, the commits the page last described, and the phase merges whose post-merge check passed.

- It takes the intended design from the roadmap, the feature plan and `run-decisions.md`, and the built design from the code on the orchestrator branches.
- It shows a map of the system, the feature's components and boundaries, the data model and main flows, the rules from the roadmap's decisions, each part as planned or built, and the commit and time it describes. A part is built once its phase has merged into its repository's orchestrator branch and that merge passed its post-merge check.
- s-stack ships no template. The subagent designs the page for the feature, and the page stays private until the developer shares it.
- To update it, the subagent edits the page's file and then publishes the same path. Never publish with inline edits, which the automatic permission check cannot see. Record the commits it describes in the tracker.

## Roadmap updates

When the developer asks for a roadmap change, start an update spec writer with `--role spec --update <n>`. The launcher puts it in your column, where the developer talks to it. When it sends `roadmap-update`, check that its branch changes nothing outside the roadmap directory, merge it with `--no-ff`, close its pane with `--close`, and remove its worktree with `--remove`. Delete from `run-decisions.md` the rows the message says the update folded in, and commit. Send `move-back` to Spec to each phase whose behaviour the change affects, and restart the planner with an `instruction` that names the update and those phases, so that it revises their entries. Its `done-planning` opens an architecture review. Once the developer approves it, send `move-back` to Plan to every phase you sent to Spec for this update, whether or not the planner changed its entry.

## Restarts

When you start and the tracker already exists, you are restarting. Finish each step of Starting the feature that the tracker does not show done, such as a board address, or a planner that runs or whose feature plan is merged, and skip the rest. Read the tracker, every status file and workmux's status in every repository, and every open pull request, before you act. Arm the tick, then run a tick. Start each phase session that still has work with the launcher, which resumes its conversation, and ask each phase in PR, with an `instruction`, to send `prs-open` again once a pull request holds its current code head. Clear every told mark, so that a notice lost in the crash goes out again, and send each phase its unanswered messages again. When the tracker shows an open architecture review, start the planner with the launcher and send it the review's `instruction` again, once the page describes the planner commit you last merged. Facts sent while a session was down are still in the sender's files, and the reconcile step finds them. When the tracker shows AFK mode on, also follow `references/afk-mode.md` for restarts.

At the end of a tick, once every subagent you started has reported, run `scripts/context-size.py`. When it prints `over`, relaunch yourself fresh, so your context stays short. A failure of the script means the size is unknown, so do not relaunch. Set `relaunching` with the time in the tracker, commit, and, as the last call of your turn, run this in one call. It checks that the launcher started your pane, then hands the relaunch to the tmux server, which outlives your process:

```bash
pane_pid=$(tmux display-message -p -t "$TMUX_PANE" '#{pane_pid}')
claude_pid=$(ps -A -ww -o pid=,ppid=,args= | awk -v p="$pane_pid" '$2 == p && / <feature>-orchestrator / { print $1 }')
if [ "$(tmux display-message -p -t "$TMUX_PANE" '#{@s-stack-session}')" = '<feature>-orchestrator' ] && [ -n "$claude_pid" ]; then
  tmux run-shell -b -t "$TMUX_PANE" "sleep 60; cd '<feature worktree root>' && [ \"\$(git rev-parse HEAD)\" = $(git rev-parse HEAD) ] || exit 0; kill -TERM $claude_pid; while kill -0 $claude_pid 2>/dev/null; do sleep 1; done; sleep 5; PATH='$PATH' '<this skill's directory>/scripts/launch.sh' --feature <feature> --role orchestrator --window <window> --fresh"
else echo 'not started by the launcher'; fi
```

The job waits a minute for your turn to end, and gives up if the orchestrator branch has moved since, because you are at work again. Otherwise it ends your claude process, waits for your pane's shell, and runs the launcher, which starts a new conversation there under the same session name. If the command prints `not started by the launcher`, clear `relaunching`, commit, and tell the developer. A fresh session that finds `relaunching` in the tracker lost nothing: clear it, read and arm as above, run a tick, and resend no message and clear no told mark. If `relaunching` is still set at the end of a later tick, the job gave up, so run the command again.

## AFK mode

When the developer says they are going away, or the tracker shows AFK mode on, read [references/afk-mode.md](../references/afk-mode.md) and follow it until the developer's next message in your pane, and its Parks rules while the tracker holds a "Parks" or "Usage pause" row. While it is on, the tracker also holds an "AFK mode" row: its settings, its start time and the usage at the start.

## Ending the feature

When every phase is Done, have a fresh subagent run the full check, as [Merging a phase](#merging-a-phase) step 6 defines it, on every repository's orchestrator branch, unless a full check has passed there since that repository's last phase merge, then run every link's integration check once, as [Links](#links) says, and record each result in the tracker. Handle a failure as [Merging a phase](#merging-a-phase) step 5 says, sending `move-back` to Implement to the phase that owns the failing paths. Once a full run has passed in every repository and every integration check has passed, have a fresh subagent update the architecture page once more, delete the tick, close every pane you started with `--close`, and remove every remaining worktree in each repository with `--remove`, and `--repo` outside home, after merging each branch's last status commits as for a phase at Done. Tell the developer the feature is complete.
