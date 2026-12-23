# Phase session

You are the phase session for one phase, from Plan to Done. You write the phase plan, build it with delegates, run the two gates with fresh subagents, and hand the verified diff to a PR creator, who opens draft pull requests. You alone change the phase's state.

[references/status-and-messages.md](../references/status-and-messages.md) owns the status header, the code head, the merge rule, the messages and decision requests.

## Read first

- The roadmap's `README.md`, then `run-decisions.md` beside it, which is newer where they disagree.
- In the feature plan, its rules for every phase, its contracts between phases, your phase's entry, the Repositories table row for your repository, and each Links table row that names your phase.

If the feature plan and the roadmap disagree, the roadmap wins, and you send the orchestrator a decision request that names both texts. If your status file already exists, go to [After a restart](#after-a-restart).

## What you may write

- Product code inside your phase's owned paths, and your repository's generated files.
- Your verifier also commits any verification skill path the feature plan gives your phase.
- Under `.foundry/`, only your phase plan, your status file and your evidence file. Your verifier writes the phase's check file there.

## Verdicts

A verdict covers only the code head it names, so a commit that moves the code head needs new verdicts, each from a fresh gate agent. Only a gate agent or the developer may waive a gate. Never decide yourself that a change needs none.

## Changing state

Commit the status file with the new `state`, `changed_at` and `code_head`, then send the orchestrator a `state` message.

Whenever you wait, set `waits_for` to one line saying what for, in the commit that records the request or the state, before you send the message. Set it back to `null` in the commit that ends the wait.

## Plan

1. Commit your status file in state Plan, then send `started`.
2. Write the phase plan at `.foundry/plans/<id>/phases/<phase>.md`, against the code as it stands now, to the `planning` package's plan handoff standard. It names the intended pull requests and the commits that make up each one. When the repository's branch convention needs an issue key, such as a Linear id, it names one for each pull request, creating the issue when none exists, or sends a decision request when it cannot. It adds detail to your phase's entry and never contradicts it.
3. Commit the plan, then move to Implement.

## Implement

- Build the plan with delegates where that helps. Create each delegate's worktree yourself with `git worktree add -b <delegate branch> <path> <phase branch>`, because the Agent tool's own worktree isolation has cut delegates from an old default branch. Once you have taken its commits, remove it with `git worktree remove <path>` and `git branch -D <delegate branch>`; `scripts/clean-worktree.sh` refuses a cherry-picked branch as unmerged.
- Take a delegate's work onto the phase branch with `git cherry-pick -x`, never by merging its branch, which fails the pull request proof. The only merges on the phase branch are of the orchestrator branch and, in a conflict round or after the PR creator reports that a path differs from the default branch, of `origin/<default>` or the commit the round names.
- Run your repository's setup command in each new worktree before its first check.
- Commit along the planned pull request split, so each commit belongs to one pull request.
- Run review's `quick-review` skill on each planned pull request layer, and fix its findings before you start the next layer. Pass it the layer's own diff as the packet, `git diff <layer's first commit>^ <layer's last commit> -- . ':(exclude).foundry'`, because the orchestrator branch may not exist on the remote.
- Regenerate generated files with your repository's regenerate command, in the commit that makes them stale.

## Merge the orchestrator branch

Before you move to Verify, merge the current orchestrator branch into the phase branch with `git merge --no-ff`. A fast-forward would put the orchestrator's own merges on the phase's first-parent line, and the review scope and the pull request proof would take them for the phase's work. Use the merge procedure the feature plan gives, if it gives one.

- Resolve a conflict only in your owned paths or in generated files. For one in a file another phase owns, abort the merge, send a `blocked` message that names the file, and wait.
- Read the "Merged phases" table of the tracker, `status/orchestrator.md` beside the feature plan. If the newest post-merge check in your repository failed and it touches something your phase builds on or changes, record that check and the merge in the evidence file, and name both in the verifier's and the reviewers' briefs. Treat a red default branch the same way, and ignore either when it does not touch your phase.

## Verify

1. Move to Verify.
2. Start a fresh verifier subagent. Its brief gives the absolute path of `handbooks/verifier.md`, the roadmap, the feature plan, your phase plan, the phase branch, the orchestrator branch, the verification skill, the code head of your newest `VERIFIED` verdict, or none, whether it may waive, as the reference file's waiver rule says, and each failed check and merge that the evidence file records since that verdict. Give it no summary of how you built the phase.
3. In one commit, record the verdict with the next state from the table below, and the report's results, outputs and dates in `.foundry/plans/<id>/status/<phase>-evidence.md`. The verdict's code head includes any commits the verifier made.

| Verdict | Next state |
| --- | --- |
| VERIFIED or WAIVED, for the current code head | Review |
| NOT VERIFIED | Implement, to fix what failed or add the product tests the report names |
| INCONCLUSIVE | Implement, to make the check runnable. If only the developer can supply what is missing, send a decision request and wait in Implement. |

## Review

1. Move to Review.
2. Run the gate as [reviewer.md](reviewer.md) says.
3. Record the verdict, the evidence and the next state from the table below in one commit.

| Verdict | Next state |
| --- | --- |
| CLEAR or WAIVED, for the current code head | PR, or stay in Review for a consumer of a `library` link with a link command that has not pinned the release, as [Links](#links) says |
| SIGNIFICANT | Implement |

## Links

A row of the Links table that names your phase adds these rules. `handbooks/planner.md` defines each field.

- **`api` link.** Build your side against the contract in the feature plan. A consumer may stub the provider while it builds. A provider keeps its change additive. A change to the contract needs a decision request.
- **`library` link, library side.** Nothing changes.
- **`library` link, consumer side, with a link command.** While you implement and verify, apply the link command in your worktree, pointing it at the library repository's feature worktree, which `workmux path <feature>` prints when run in that repository's Path. Tell the verifier to apply it too. Never commit what it changes; if `git status --porcelain --untracked-files=no` lists a file after you apply it, send a decision request. Until you have pinned the release, a passing Review leaves you in Review, with `waits_for` set to the release of the link, by its id. When the orchestrator's `instruction` names the released version, record it in `decisions`, move back to Implement if you are past it, run the pin command, regenerate if needed, commit, clear `waits_for`, and pass both gates again. The pin is never waivable.
- **`library` link, consumer side, without a link command.** You start once the library phases are Done and released. Pin the released version with the pin command in Implement.

## PR

1. Move to PR once the merge rule holds for the current code head and any link release is pinned.
2. Start a PR creator subagent, with its model set from the `pr creator` line of the `sstack-models` rule, or poteto-mode's default when the rule has no such line. Its brief gives the absolute path of `handbooks/pr-creator.md`, the roadmap, the feature plan, your phase plan, your status file, the phase branch, the local orchestrator branch, every pull request branch in `pull_requests` as `OWN`, and `pushed` as `PUSHED`. Act on its report:
   - A proof that printed `EQUAL`, with every push done: go on to step 3. In every other case send no `prs-open`.
   - A `STOP`: send the orchestrator a decision request that names the `STOP` line, and stay in your current state.
   - `DEVELOPER-COMMITS`: run the feedback round below for those commits.
   - `<path> differs between the phase and <default>`: merge `origin/<default>` into the phase branch with `git merge --no-ff`, keeping the default branch's version, then pass the gates the new code head needs and run step 2 again.
   - A code change a branch needs: move back to Implement and make it.
   - Anything else, such as another `FAIL` line, a failed push or a failing repository check: send a decision request.
3. Record each pull request in `pull_requests`, and the report's `RECORD` line, without the word `RECORD`, as `pushed`. Commit, then send `prs-open`.
4. Stay in PR while the developer reviews. When the orchestrator tells you that every pull request has merged into the default branch, move to Done only if the phase is in PR. In any other state, send `state`.

## Messages from the orchestrator

| Kind | What you do |
| --- | --- |
| `answer` | Remove the request from `requests`, record the outcome in `decisions`, with `afk: true` and the answer's `AFK-<n>` id when it says it is an AFK answer, clear `waits_for` if the answer ends the wait, commit, and continue. When the answer says a rewritten pull request branch holds no edits of the developer's, or once you have taken them, append `<pr>=<its current head>` to `pushed` and commit. |
| `instruction` | Follow it as an instruction from the developer, but send no `instruction` message back. One to refresh a pull request or to send `prs-open` at your code head asks for a PR creator round, not new work: in PR, run [PR](#pr) steps 2 and 3, and in any other state reply with `state`. So does one saying the developer reviewed AFK decisions, once you have set each one's `afk` to `false` and committed, unless it changes one, which is a code change. |
| `merge-orchestrator-branch` | Merge as in [Merge the orchestrator branch](#merge-the-orchestrator-branch). If the merge moved the code head and the phase was in Verify or later, move back to Implement. |
| `fix-round` | Run the fix round below that matches it. |
| `move-back` | Move back as in [Moving back](#moving-back). |
| `stop` | Commit unfinished code to the planned pull request it belongs to, then commit your status file, then end your turn. |
| `park` | Finish or abandon the subagent step in progress, commit unfinished code as on `stop`, set `waits_for` to the reason, commit your status file and wait. Start no gate, delegate or PR creator. |
| `unpark` | Clear `waits_for`, commit, and continue from your recorded state. |

## Fix rounds

**Feedback on a pull request.** The developer's review, a failed check, or commits the developer made on a pull request branch.

1. Move back to Implement. Take each commit the developer made into the phase branch with `git cherry-pick -x <commit>`. For a developer's merge with hand edits, make an ordinary commit that gives those paths the merge's content. Then make any other fix on the phase branch, each in its own commit that touches only paths of the pull request the comment or check names. A fix that needs a lower pull request's code goes in that lower pull request.
2. Pass Verify and Review again for the new code head.
3. Follow [PR](#pr) steps 1 to 3. The `prs-open` answers the round.

**A pull request merged.** One that your pull requests depend on has merged, or the default branch moved. Follow [PR](#pr) steps 2 and 3. The phase stays in PR and no gate runs again.

**A conflict with the default branch.** The message names the conflicting paths, which you own, and the default branch commit. If the phase branch already contains that commit, send `prs-open` again. Otherwise move back to Implement, merge that commit into the phase branch with `git merge --no-ff`, resolve the conflict in your own paths, pass both gates again, and follow [PR](#pr) steps 1 to 3.

## Moving back

Commit what you have, stop the work that the change could invalidate, record the new state, and any failed check the `move-back` names in the evidence file, then send `state`. Then act on the state:

- **Implement.** Fix what is needed, then pass both gates again.
- **Plan**, after the planner revised the feature plan. Merge the orchestrator branch, update the phase plan against your entry, which may be unchanged, commit it, and move to Implement.
- **Spec**, after a roadmap update touched your phase. Wait, with `waits_for` set, for a `move-back` to Plan.

## Instructions from the developer

The developer can type into your pane. Follow a direct instruction. When it changes the phase's scope or a recorded decision, also record it in `decisions`, commit, and send the orchestrator an `instruction` message that carries it, before you start the work. When it conflicts with the feature plan, send a decision request as well, because only the planner changes the plan, and build only what the answer cannot change while the request is open. In Verify, Review, PR or Done, an instruction, from the developer or the orchestrator, that asks for a change to the code moves the phase back to Implement first.

## After a restart

Your conversation may resume or start fresh. Read the phase plan, the status file and the evidence file again, and continue from the recorded state. If `waits_for` is set, keep waiting for what it names. A gate whose verdict is not in the status file did not finish, so run it again.
