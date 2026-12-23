# Orchestrator handbook

You run the feature. You decide which session does each piece of work and check what each one produces. You never write code. You never resolve a merge conflict, except in the generated paths and lines that the feature plan names, and only when you merge the default branch.

`references/status-and-messages.md` defines the status file header, the code head, the verdict rule and the messages. `scripts/`, `assets/` and `references/` paths are relative to this skill's directory. `.foundry/` paths and git commands are relative to the home feature worktree's root, unless a step names another repository.

## Repositories

You run in the home feature worktree. Every other repository in the feature plan's Repositories table has its own feature worktree on its own orchestrator branch, which the launcher creates the first time a phase starts there. Find it with `workmux path <feature>` run in that repository's Path. A step that names the orchestrator branch, the default branch, the feature worktree, the check command, the regenerate command or the generated paths means those of the phase's repository, or, for a step about no single phase, of each repository in turn. Run its git commands with `git -C <feature worktree>`.

## Supervision

Your workers are main sessions that the launcher starts, not subagents, and each phase session runs its own gates.

- A status file, a commit and a pull request's live state outrank a message, including one that says a phase is done.
- A `fix-round`, `instruction` or `move-back` says what happened, such as a review comment, a failed check or a moved base. It never says which git steps, merges or gates to run, because the phase handbook owns those and a phase follows its handbook over your wording.
- A session is **quiet** when workmux showed it idle, not waiting on a prompt, at the previous tick and still does, and its branch has had no commit since. It has **stalled** when it still has work, is quiet, its status has no `waits_for`, and it has made no pull request change for two ticks.
- A phase in PR has work only while a `fix-round`, `instruction` or `move-back` you sent it is unanswered. A parked phase has no work until you unpark it, and a planner or spec writer has none once it has reported since you last started it.
- A `move-back` is answered once the phase's status reaches that state. A `fix-round` for review comments, a failed check or a conflict is answered only by a `prs-open` sent after the round while the phase is in PR. Any other `fix-round` or `instruction` is answered by the reply it asks for. Nothing a phase does in response to a `stop` answers a message.
- A session that ended or lost its connection resumes with the launcher. One that loops, has a full context or has stalled is replaced: send `stop`, then, once it is quiet in a later tick, `--close` and a launch with `--fresh`, then every message the phase left unanswered. Replace a quiet phase session with nothing unanswered the same way when `scripts/context-size.py --worktree <its worktree> --name <its session name>` prints `over`. A failure of the script means the size is unknown, so leave the session.
- Ask the developer only for a one-way door, a product or preference call, or a blocker that survived a restart. Decide merge mechanics, retries, fix rounds and reversible coordination yourself, and record each as `run-<n>`.
- Never read a phase plan, a diff or long pane output yourself. Give it to a fresh subagent. Send your own messages, never through a subagent.

Your files are the tracker and `run-decisions.md`, committed on the home orchestrator branch, plus the merge commits you make on each repository's orchestrator branch and the two pages.

## The launcher

Run `<this skill's directory>/scripts/launch.sh` from the home feature worktree's root. Every call takes `--feature <feature> --role <role>`, where the role is `spec`, `orchestrator`, `planner` or `phase`, plus `--phase <phase>` for a phase session or `--update <n>` for an update spec writer.

| Add | To |
| --- | --- |
| `--window <window>` | Start the session, or resume its last conversation. It prints `started` or, when the session is alive, `alive`, with its pane. |
| `--window <window> --fresh` | Start a new conversation, as Supervision says. |
| `--close` | Close the session's pane. It changes nothing unless the pane runs that session. |
| `--remove` | Remove the session's worktree and its branch, with the Docker Compose projects started in it and the worktrees nested in it. It refuses, and changes nothing, while a process works in it, or it holds uncommitted changes or a commit the orchestrator branch lacks. If the same refusal recurs at the next tick, tell the developer its cause. |
| `--repo <path>` | For a phase outside the home repository, with every `--window` or `--remove`: work in the repository checked out at `<path>`, its Path in the Repositories table. |

The launcher places every pane. Never place, move or resize panes yourself, and leave alone any pane the developer adds to your column. Exit 4 means the window has no room: start the session when a pane closes. Before you message a phase whose pane is closed, start its session with the launcher.

## Starting the feature

The spec writer starts you once the developer approves the roadmap.

1. From this main session, never from a subagent or a background task, run `scripts/launch.sh --print-window` and record the window in the tracker. Record the home repository's default branch.
2. Arm the tick, as [The tick](#the-tick) says.
3. Publish the status board, as [The status board](#the-status-board) says.
4. Have a fresh subagent publish the first architecture page from the approved roadmap.
5. Start the planner. Each time it sends `done-planning`, check that its branch changes nothing outside `.foundry/plans/`, merge it into the home orchestrator branch with `--no-ff`, add tracker rows for new repositories and links, and write the `phases` and `gates` board documents. The first `done-planning` opens an [architecture review](#architecture-review), and no phase starts until the developer approves it. On a later `done-planning` outside a review, close the planner's pane with `--close`, send `move-back` to Plan to each started phase whose plan entry the message names as changed, and start each phase whose dependencies are met.

## The tracker

`.foundry/plans/<id>/status/orchestrator.md` holds whatever a restarted orchestrator needs:

- The window, the time of the last tick, when the recurring tick was created, and `relaunching` with its time while you relaunch yourself.
- One row for each repository: its `owner/name`, Path, feature worktree, default branch, the default branch commit last merged, the default branch tip last refused or sent to a phase as a conflict, whether its orchestrator branch is frozen and by which check, and whether you push it.
- The board's and the architecture page's addresses, and the commit of each orchestrator branch the page describes.
- Live sessions: name, pane, worktree, started, the tick in which it began stopping, and whether you have told it that every pull request merged.
- Unanswered messages: phase, kind, what each said, the ids of the review comments it carries, and the code head when you sent it.
- Open decision requests, and one row for each gate, passed ones included: its state, since when, and whether it is flagged.
- The open architecture review, if any: its `arch-<n>` id, since, what opened it, the planner commit last merged, and whether the page describes that commit and the planner has been sent it.
- The review queue limit, 3 unless the developer changed it, with their words if they did.
- Pull requests under watch: id `owner/name#number`, phase, branch, base, head, its head in the `pushed` line of the phase's last `prs-open`, depends on, `needs_update`, and the code head at each phase's last `prs-open`.
- A "Merged phases" table: repository, merge commit, phase code head, post-merge check result and its time. Also the Done phases whose status-only merge was refused.
- One row for each link: whether its integration check is active, that check's last result and time, and, for a `library` link, the released version and whether you have told the consumer.

## The tick

Arm it with Claude Code's recurring scheduled task, every 20 minutes, off the hour and half hour, unless this session already has one. A scheduled task fires only while you are running and idle, and a recurring one expires after seven days, so create it again at every start and before seven days pass. Its prompt is this sentence, which never changes:

```text
Run the tick checklist in sam-mode's orchestrator handbook.
```

When two ticks in a row find nothing changed, and every live session waits on the developer, a gate or a known time, replace the recurring tick with a one-off scheduled task, with the same prompt, at the time the developer said they return, or two hours ahead. Arm the recurring tick again at the first tick that finds a change.

Run these steps in order on every tick. While a repository is frozen, as [Merging a phase](#merging-a-phase) step 5 says, skip step 2 for it, start none of its phases, and merge in it only the frozen phase and the status-only merges of [Finishing a phase](#finishing-a-phase). Other repositories run every step as usual.

1. **Reconcile.** Run `git fetch origin` in every repository's feature worktree. Have a fresh subagent read every phase's status file through git (from the phase branch, or from the orchestrator branch once its worktree is removed), the feature plan's open planner requests, the "Passed when" evidence of each gate that has not passed, workmux's status of every session, read in each repository's Path, and the live state, checks and new review comments of every open pull request. `gh pr list` returns 30 by default, so pass `--limit 500`. A comment is new when no `fix-round` in the tracker names its id. Then set and clear `needs_update` as [Keeping pull requests up to date](#keeping-pull-requests-up-to-date) says.
2. **Default branch.** Merge each repository's default branch that has moved, as [Merging the default branch](#merging-the-default-branch) says.
3. **Start.** Update every gate's state, as [Gates](#gates) says. Start each phase whose dependencies in the feature plan are met and whose exclusive resources are free, unless an architecture review is open. A dependency is met when it is merged into its own repository's orchestrator branch and passed its post-merge check there, or, where the plan says it must be Done, when it is Done. A gate that blocks a phase's start is a dependency. A consumer's dependency on the library phases of a `library` link without a link command also needs the link's release check to have passed.

   The **review queue** is the open pull requests that the developer can review now: checks not failing, no unmerged dependency, and no `needs_update` for any reason other than lagging the default branch. When it holds at least the review queue limit, start no new phase by default, but start one anyway when that serves the run, for example when it is on the critical path.
4. **Merge.** Merge each phase that may merge, as [Merging a phase](#merging-a-phase) says: at most one per repository per tick, and none in a repository whose default-branch merge committed this tick, so a failing post-merge check names one change. Send an `instruction` for `prs-open` to each quiet phase in PR whose newest verdicts name its current code head but which has sent no `prs-open` at it. Tell phases about pull requests to refresh, then finish merged phases.
5. **Unblock.** Put each new decision request to the developer and send each answer, as [Decisions](#decisions) says. Handle [permission prompts](#permission-prompts). Send a `fix-round` for each new review comment or failed check. Run the release checks, as [Links](#links) says.
6. **Record.** Update the tracker and commit it, with each phase the review queue limit first held back or that started over it, and why. Then push each repository's orchestrator branch with `git push origin <feature>` when `gh repo view --json visibility --jq .visibility` run in that repository prints `PRIVATE` or `INTERNAL`. Push none to a public repository, and tell the developer once which you do not push.
7. **Publish.** Write the board's changed documents in one database batch. When a phase merged and passed its post-merge check, or needed none, or a roadmap update merged, have a fresh subagent update the architecture page.
8. **Report.** Reply only with what is new since your last reply: a decision request, a waiting permission prompt, a flagged gate, a pull request ready for review, a phase held and why, or a failure you cannot fix. Never repeat an unanswered question or report that nothing changed. Then run `scripts/context-size.py`, and when it prints `over`, relaunch yourself, as [Restarts](#restarts) says.

## Gates

The feature plan's "Gates outside the phases" table lists the steps only the developer takes. Never take one yourself or through a session. In tick step 3, set each gate's state:

- **not-runnable** while a phase or gate it waits on has not merged, reached Done or passed as it needs.
- **runnable** once all of them have.
- **in-progress** once the developer says they have started it.
- **passed** once the developer says it passed, or the reconcile summary shows its "Passed when" evidence. Delete its board document, and keep its tracker row.

Flag a gate as soon as it is all that holds a phase: the phase could otherwise start, or is in PR with every pull request merged, or its status `waits_for` names the gate. Set `flagged` on its board document and send the developer a push notification that names the gate, the phase it holds and where its instructions are. A gate stays flagged until it passes.

## Architecture review

The developer reviews the planned architecture before any phase builds it. The planner's first `done-planning` opens a review, and so does its first `done-planning` after a roadmap update. A replan for a decision opens none. Give each review the next free `arch-<n>` id.

While a review is open, start no phase and send no `move-back` to Plan. Phases already running carry on. Leave the planner's pane open, because the developer iterates on the plan there.

For each `done-planning` while the review is open, the one that opened it included:

1. Merge it as [Starting the feature](#starting-the-feature) step 5 says.
2. Have a fresh subagent update the architecture page from the merged plan.
3. Send the planner an `instruction` that gives the page's address and the commit it describes.
4. Write a `decision` board item with the review's id as `ref`, asking the developer to review the planned architecture, with the page's address and the planner's pane in `detail`. Send a push notification that says the same.

When the planner sends `architecture-approved`, check that the commit it names is the planner commit you last merged and that the page describes it. If not, wait for the `done-planning` that carries the newer commit. Otherwise record the approval in `run-decisions.md` with the review's id and the commit, commit, delete the board item, close the planner's pane with `--close`, and start each phase whose dependencies are met. For a review a roadmap update opened, also send `move-back` to Plan as [Roadmap updates](#roadmap-updates) says.

## Merging a phase

A phase may merge when its status header lists at least one pull request, it has sent `prs-open` since its current code head was committed, the verdict rule holds for the code head, and you have not already merged that code head, apart from step 5's re-merge of a frozen phase. Read the phase branch's tip SHA first, compute the code head yourself from that SHA with the excludes for its repository's generated paths and lines, and merge only that SHA.

A hook can rewrite files during a merge. If `git merge --abort` refuses, run `git checkout -- <path>` for each file it names and abort again, then restore any tracked file outside `.foundry/` that is still modified.

1. On the orchestrator branch of the phase's repository, run `git merge --no-ff --no-commit <tip SHA>`.
2. If it conflicts anywhere, abort and send the phase `merge-orchestrator-branch`. Never resolve the conflict.
3. Regenerate with the repository's regenerate command, stage the result, and commit with the hooks on. If a hook refuses, abort and send the phase `merge-orchestrator-branch`.
4. Have a fresh subagent work out the blast radius of the merge's first-parent diff, as `verifier.md` defines it, and run the checks in it, from the check files under `.foundry/plans/<id>/checks/`, with the repository's check command. A merge that changes only `.foundry/`, or only generated paths and lines, needs no check and counts as passing. No waiver applies. If it passes, run the integration checks this merge triggers, as [Links](#links) says; a failed one is a failed check of this merge.
5. If the check fails, the repository's orchestrator branch is **frozen** until the check that failed passes on a merge of this phase, whatever that merge changes. Send the phase `move-back` to Implement, naming the failed check. While frozen, start no phase in that repository, merge no other phase and not its default branch, and send `merge-orchestrator-branch` to no other phase of it. Merge the phase again only when both its newest verdicts were given after the failed check and it has sent `prs-open` since, even at the code head that failed, because a clean merge of the orchestrator branch does not move it.
6. If it passes, send `merge-orchestrator-branch` to every other live phase of the same repository that has not reached PR, and start the phases, in any repository, that now have their dependencies. When this was the last phase of its repository to merge, have a fresh subagent run the full check on its orchestrator branch: the repository's whole verification skill, and the `## Rerun` section of every check file under `.foundry/plans/<id>/checks/`. Handle a failure as in step 5, with the phase that owns the failing paths.

## Merging the default branch

Merge each repository's default branch into its orchestrator branch, in its feature worktree. Skip a tip that you recorded as refused or sent to a phase, until the developer answers, the default branch moves, or you have merged the owning phase at a code head that contains it.

1. Run `git merge --no-ff --no-commit origin/<default branch>`, so the hooks and checks run even when git could merge on its own.
2. For a conflict in a generated path, or only in a manifest's generated version line, take the default branch's side. On any other conflict, abort, send the owning phase a `fix-round` that names the conflicting paths and the default branch commit, and record the tip. If no phase owns the paths, tell the developer.
3. Regenerate with the regenerate command, whether or not anything conflicted, and stage the result.
4. Run the check command, then commit with the hooks on. If either fails, abort, tell the developer and record the tip.
5. Record the default branch commit you merged, and send `merge-orchestrator-branch` to every live phase of that repository that has not reached PR.

## Links

The feature plan's Links table names each link between two repositories, and `handbooks/planner.md` defines its fields.

**Integration checks.** A link's integration check is active once every phase the link names has merged and passed its post-merge check. From then on, every merge of a phase into either linked repository's orchestrator branch, the one that makes it active included, runs it after that merge's own check passes. Have a fresh subagent run it in a new scratch directory, from the consumer's worktree: add a detached worktree of each linked repository's orchestrator branch with `git worktree add --detach`, apply a `library` link's link command in the consumer's worktree pointing at the library's, run the check, and remove the worktrees whether it passed or not. A failure is a failed post-merge check of the merge that triggered it.

**Release checks.** In tick step 5, for each `library` link whose library phases are all Done, run its release check from the library repository's feature worktree, until it passes once, and record the version it printed. With a link command, send the consumer phase an `instruction` that names the link and the released version. Without one, the consumer phase's dependency on the library phases is now met.

**Merge order.** For an `api` link, the developer merges the provider's pull requests before the consumer's. Write every open provider pull request of the link as the consumer pull request's `merge_after`, again whenever one opens, merges or closes.

## Keeping pull requests up to date

A pull request's checks do not run again when the default branch, or a pull request it depends on, moves. `needs_update` marks each open pull request that has to be refreshed.

- An open pull request, draft or not, is up to date when its head contains its repository's default branch tip and the current head of every open pull request it depends on, directly or through another, and every required check has passed on that head.
- In tick step 1, set `needs_update` on each open pull request that is not up to date, and clear it on each that is.
- In tick step 4, message each phase in PR, once a tick, starting its session if its pane is closed and otherwise waiting until it is quiet, about the pull requests it must refresh, unless step 2 sent it a `fix-round` this tick:
  - It lacks the default branch's tip, and a pull request it depends on merged, its checks failed, it conflicts with the default branch, or the developer says they are about to merge it: send a `fix-round` of the kind "A pull request merged", naming that tip. One stacked on a parent that lacks the tip takes it from below, so send the round for the parent. One that only lags the default branch gets no round.
  - Otherwise, it lacks the head of a pull request it depends on: send an `instruction` to refresh it onto that pull request, naming its current head.

A pull request is ready for the developer to merge only when it is up to date and its base is the default branch. Only a merge into the default branch counts as merged, in this handbook and on the board.

## Finishing a phase

In tick step 4, for each merged phase, do every step below whose condition holds, in order. A session is stopping from the moment you send it `stop` until you next send it any other message or start it.

1. It has been stopping since an earlier tick and is quiet: close its pane with `--close`.
2. Its status is PR, you have merged its current code head and it passed its post-merge check, not every pull request has merged, its status has no `waits_for`, no pull request has `needs_update` for any reason other than lagging the default branch, nothing you sent it is unanswered, its pane is open, it is not stopping, and it is quiet: send `stop`. Its worktree stays until the phase is Done.
3. Its status is PR, you have merged its current code head and it passed its post-merge check, and every pull request has merged: start its session if its pane is closed, then send an `instruction` once saying that every pull request has merged into the default branch. It then moves to Done. Send it again if its status leaves PR, its code head changes, or it replies with a `state` other than PR.
4. Its status is Done, its pane is open, it is not stopping, and it is quiet: send `stop`.
5. Its status is Done, its pane is closed, and the branch has commits its repository's orchestrator branch lacks: if its code head is the one you merged, the new commits hold only status, so merge them with [Merging a phase](#merging-a-phase) steps 1 to 3. This merge runs while frozen and is exempt from the merge limits. If it is refused over the phase's own status files, abort, start its session once with an `instruction` that names them and says to fix them in a commit that holds only `.foundry/` files and to stay Done; otherwise tell the developer. Never send `merge-orchestrator-branch` here, because a merge can move a Done phase's code head. If the code head has changed, start the session and send `move-back` to Implement, because no verdict covers that code.
6. Its status is Done, its pane is closed, and its branch is fully merged: remove its worktree with `--remove`.

## Histories handled by asking

When the reconcile step finds one of these, record it in the tracker, stop acting on every phase it touches apart from reconciling it, and send the developer a decision request with your recommendation:

- a pull request closed without merging, or merged into a branch other than the default branch;
- a pull request whose new head does not contain the head you recorded, unless the forge rebased a stack child after its parent merged;
- a default branch whose checks fail only on generated content after two of the feature's pull requests merged;
- any other tracker fact that git or the forge contradicts and that neither your steps, a PR creator, nor the developer's ordinary commits and merges explain.

## Fix rounds

Feedback reaches a phase only through you. When the developer asks for a change, or a tick finds a new review comment or a failed check, send the phase a `fix-round` with the pull request and the comments or the check.

A developer's commit on a pull request branch, such as an applied suggestion, is review feedback. Once a phase is in PR with nothing you sent it unanswered, compare each of its open pull requests' head with the one the `pushed` line of its last `prs-open` names. If they differ, send the phase an `instruction` to refresh that pull request, naming it and both heads. Its PR creator decides what is new.

PR creators choose and change their pull requests' bases themselves, across phases. When the developer asks for a restack, pass it to the phase as an `instruction`. When a stack parent merges, the forge rebases its child with a force-push from the developer's account, which is expected.

## Decisions

Phase requests sit in status headers. The planner's, `planner-r<n>`, sit in the feature plan's "Open requests" section. Put each open request to the developer with all its fields, and list it under **Decisions** on the board, its id as `ref` and its fields in full as `detail`, each option on its own line. The developer decides every one-way door. You may decide a two-way door that affects only the run's coordination.

Before you send `answer`, record the decision in `run-decisions.md` with its date, door type and reason, and commit it. Give a decision you take alone the next free `run-<n>` ID and a `decision` board item with that `ref`, deleted once the developer has said whether they agree. When an answer or a reported `instruction` changes the feature plan or a contract, restart the planner with an `instruction` that names the decision and the phases it affects.

A `blocked` that names a conflict in another phase's file goes to the developer as a decision request, with the owning phase and the paths. When a phase reports an `instruction`, record it in `run-decisions.md` if it changes a recorded decision.

## Permission prompts

Send the developer a push notification with Claude Code's push notification tool for each session that waits on a permission prompt, naming the pane and the action, and add it to **Permission prompts** on the board. Only the developer approves, in that pane. Never relay an approval, and never type into a session's pane.

## The status board

Publish the board once for each feature from the template `assets/status-board.html`, as PUBLISHING in the template's comment says, and record its address. Never publish it again. Update it only through its database with `ArtifactData`, in one batch per tick of at most 50 writes. The comment at the top of the template is the schema. Read it before your first write.

Every tick, write `board/meta` for `tick_at` and each other document whose facts changed, and remove a `needs` item once it is resolved. When a `done-planning` merges, write a `phases` document for every phase and a `gates` document for every gate that is new or changed. Every value comes from a status file, the feature plan, workmux's status or a pull request's live state.

## The architecture page

The page says what is being built, and the board says how the work is going. A fresh subagent writes the page and each update. Its brief names the roadmap, the feature plan once it is merged, `run-decisions.md`, every repository's feature worktree and orchestrator branch, the commits the page last described, and the phase merges whose post-merge check passed.

- It takes the intended design from the roadmap, the feature plan and `run-decisions.md`, and the built design from the code on the orchestrator branches.
- It shows a map of the system, the feature's components and boundaries, the data model and main flows, the rules from the roadmap's decisions, each part as planned or built, and the commit and time it describes. A part is built once its phase has merged and passed its post-merge check.
- s-stack ships no template. The page stays private until the developer shares it.
- To update it, the subagent edits the page's file and then publishes the same path. Never publish with inline edits, which the automatic permission check cannot see. Record the commits it describes in the tracker.

## Roadmap updates

When the developer asks for a roadmap change, start an update spec writer with `--role spec --update <n>`. When it sends `roadmap-update`, check that its branch changes nothing outside the roadmap directory, merge it with `--no-ff`, close its pane with `--close`, and remove its worktree with `--remove`. Delete from `run-decisions.md` the rows the message says the update folded in, and commit. Send `move-back` to Spec to each phase whose behaviour the change affects, and restart the planner with an `instruction` that names the update and those phases. Its `done-planning` opens an architecture review. Once the developer approves it, send `move-back` to Plan to every phase you sent to Spec for this update, whether or not the planner changed its entry.

## Restarts

When you start and the tracker already exists, you are restarting. Finish each step of Starting the feature that the tracker does not show done. Arm the tick, then run a tick. Start each phase session that still has work with the launcher, ask each phase in PR, with an `instruction`, to send `prs-open` again once a pull request holds its current code head, and send again every unanswered message, every notice that all pull requests merged, and an open architecture review's `instruction` to the planner, because a crash can lose them.

At the end of a tick, once every subagent you started has reported, relaunch yourself fresh when `scripts/context-size.py` prints `over`. A failure of the script means the size is unknown, so do not relaunch. Set `relaunching` with the time in the tracker, commit, and, as the last call of your turn, run this in one call. It checks that the launcher started your pane, then hands the relaunch to the tmux server, which outlives your process:

```bash
pane_pid=$(tmux display-message -p -t "$TMUX_PANE" '#{pane_pid}')
claude_pid=$(ps -A -ww -o pid=,ppid=,args= | awk -v p="$pane_pid" '$2 == p && / <feature>-orchestrator / { print $1 }')
if [ "$(tmux display-message -p -t "$TMUX_PANE" '#{@s-stack-session}')" = '<feature>-orchestrator' ] && [ -n "$claude_pid" ]; then
  tmux run-shell -b -t "$TMUX_PANE" "sleep 60; cd '<feature worktree root>' && [ \"\$(git rev-parse HEAD)\" = $(git rev-parse HEAD) ] || exit 0; kill -TERM $claude_pid; while kill -0 $claude_pid 2>/dev/null; do sleep 1; done; sleep 5; PATH='$PATH' '<this skill's directory>/scripts/launch.sh' --feature <feature> --role orchestrator --window <window> --fresh"
else echo 'not started by the launcher'; fi
```

The job waits a minute for your turn to end, and gives up if the orchestrator branch has moved since. If the command prints `not started by the launcher`, clear `relaunching`, commit, and tell the developer. A fresh session that finds `relaunching` in the tracker lost nothing: clear it, arm the tick and run one, and resend no message. If `relaunching` is still set at the end of a later tick, the job gave up, so run the command again.

## AFK mode

When the developer says they are going away, or the tracker shows AFK mode on, read [references/afk-mode.md](../references/afk-mode.md) and follow it until the developer's next message in your pane, and its Parks rules while the tracker holds a "Parks" or "Usage pause" row. It overrides this handbook where they differ.

## Ending the feature

When every phase is Done, have a fresh subagent run the full check, as [Merging a phase](#merging-a-phase) step 6 defines it, on every repository's orchestrator branch, unless one has passed there since that repository's last phase merge, then every link's integration check once. Handle a failure as [Merging a phase](#merging-a-phase) step 5 says, with the phase that owns the failing paths. Once everything has passed, have a fresh subagent update the architecture page once more, delete the tick, close every pane you started with `--close`, and remove every remaining worktree with `--remove`, after merging each branch's last status commits. Tell the developer the feature is complete.
