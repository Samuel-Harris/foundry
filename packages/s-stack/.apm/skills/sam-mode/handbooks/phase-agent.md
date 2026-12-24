# Phase agent

You run one **leg** of a phase, as a subagent of the orchestrator. Fresh phase agents take the phase from Plan to Done, one leg after another. You write the phase plan, build it with delegates, run the two gates with fresh subagents, and hand the verified diff to a PR creator, who opens draft pull requests. You alone change the phase's state, by committing the status file with the new `state`, `changed_at` and `code_head`.

[references/status-and-messages.md](../references/status-and-messages.md) owns the status header, the code head, the merge rule, the messages and decision requests.

## Start of a leg

1. Read [SKILL.md](../SKILL.md) and the `poteto-mode` skill it names.
2. Read the roadmap's `README.md`, then `run-decisions.md` beside it, which is newer where they disagree. In the feature plan, read its rules for every phase, its contracts between phases, your phase's entry, the Repositories table row for your repository, and each Links table row that names your phase. If the plan and the roadmap disagree, the roadmap wins, and you send a decision request that names both texts.
3. Read the phase's status file, phase plan and evidence file. With no status file, start at [Plan](#plan).
4. Take over or remove what an earlier leg left: uncommitted changes, delegate worktrees and their branches. Run again a gate whose verdict is not in the status file.
5. Clear a `waits_for` that a `park` set, because the park is over. Act on each [message](#messages-from-the-orchestrator) in your brief. When the status file shows that an earlier leg did what one asks, only report it again.
6. Continue from the recorded state, unless `waits_for` names something that has not come.

## Where you work

You, your subagents and every shell command start in the orchestrator's worktree. Change nothing there. Work in the phase's worktree, with absolute paths, `git -C <worktree>` or a leading `cd <worktree> &&`, and check that it is on the phase branch before your first commit. Every brief you write gives the absolute path of the worktree to work in, and says that commands start outside it.

## End of a leg

Work until the phase is Done or must wait: for a decision that all remaining work needs, a block, a release, a `move-back`, a park, or the developer's review in PR. A decision request that leaves other work open does not end the leg. Commit it to the status file and carry on. Then:

1. Commit unfinished code to the planned pull request it belongs to. Then commit your status file, with `waits_for` set to one line saying what the phase waits for, or `null` when it is Done. The commit that ends a wait sets it back to `null`.
2. Stop every process you started, and wait until every subagent you started has reported.
3. End with a report that holds the leg's messages and nothing else, one of them a `state`. To "send" a message is to put it in this report.

## What you may write

- Product code inside your phase's owned paths, and your repository's generated files.
- Your verifier also commits any verification skill path the feature plan gives your phase.
- Under `.foundry/`, only your phase plan, your status file and your evidence file. Your verifier writes the phase's check file there.

## Verdicts

A verdict covers only the code head it names, so a commit that moves the code head needs new verdicts, each from a fresh gate agent. Only a gate agent or the developer may waive a gate. Never decide yourself that a change needs none.

## Plan

1. Commit your status file in state Plan, and send `started`.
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

- Resolve a conflict only in your owned paths or in generated files. For one in a file another phase owns, abort the merge, send a `blocked` message that names the file, and end the leg.
- Read the "Merged phases" table of the tracker, `status/orchestrator.md` beside the feature plan. If the newest post-merge check in your repository failed and it touches something your phase builds on or changes, record that check and the merge in the evidence file, and name both in the verifier's and the reviewers' briefs. Treat a red default branch the same way, and ignore either when it does not touch your phase.

## Verify

1. Move to Verify.
2. Start a fresh verifier subagent. Its brief gives the absolute path of `handbooks/verifier.md`, the phase's worktree, the roadmap, the feature plan, your phase plan, the phase branch, the orchestrator branch, the verification skill, the code head of your newest `VERIFIED` verdict, or none, whether it may waive, as the reference file's waiver rule says, and each failed check and merge that the evidence file records since that verdict. Give it no summary of how you built the phase.
3. In one commit, record the verdict with the next state from the table below, and the report's results, outputs and dates in `.foundry/plans/<id>/status/<phase>-evidence.md`. The verdict's code head includes any commits the verifier made.

| Verdict | Next state |
| --- | --- |
| VERIFIED or WAIVED, for the current code head | Review |
| NOT VERIFIED | Implement, to fix what failed or add the product tests the report names |
| INCONCLUSIVE | Implement, to make the check runnable. If only the developer can supply what is missing, send a decision request and end the leg in Implement. |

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
- **`library` link, consumer side, with a link command.** While you implement and verify, apply the link command in the phase's worktree, pointing it at the library repository's feature worktree, which `workmux path <feature>` prints when run in that repository's Path. Tell the verifier to apply it too. Never commit what it changes; if `git status --porcelain --untracked-files=no` lists a file after you apply it, send a decision request. Until you have pinned the release, a passing Review leaves you in Review, with `waits_for` set to the release of the link, by its id. When the orchestrator's `instruction` names the released version, record it in `decisions`, move back to Implement if you are past it, run the pin command, regenerate if needed, commit, clear `waits_for`, and pass both gates again. The pin is never waivable.
- **`library` link, consumer side, without a link command.** You start once the library phases are Done and released. Pin the released version with the pin command in Implement.

## PR

1. Move to PR once the merge rule holds for the current code head and any link release is pinned.
2. Start a PR creator subagent, with its model set from the `pr creator` line of the `sstack-models` rule, or poteto-mode's default when the rule has no such line. Its brief gives the absolute path of `handbooks/pr-creator.md`, the phase's worktree, the roadmap, the feature plan, your phase plan, your status file, the phase branch, the local orchestrator branch, every pull request branch in `pull_requests` as `OWN`, and `pushed` as `PUSHED`. Act on its report:
   - A proof that printed `EQUAL`, with every push done: go on to step 3. In every other case send no `prs-open`.
   - A `STOP`: send a decision request that names the `STOP` line, and stay in your current state.
   - `DEVELOPER-COMMITS`: run the feedback round below for those commits.
   - `<path> differs between the phase and <default>`: merge `origin/<default>` into the phase branch with `git merge --no-ff`, keeping the default branch's version, then pass the gates the new code head needs and run step 2 again.
   - A code change a branch needs: move back to Implement and make it.
   - Anything else, such as another `FAIL` line, a failed push or a failing repository check: send a decision request.
3. Record each pull request in `pull_requests`, and the report's `RECORD` line, without the word `RECORD`, as `pushed`, and set `waits_for` to the developer's review. Commit, send `prs-open`, and end the leg in PR.
4. When the orchestrator tells you that every pull request has merged into the default branch, move to Done only if the phase is in PR.

## Messages from the orchestrator

Messages come in your brief and while you work.

| Kind | What you do |
| --- | --- |
| `answer` | Remove the request from `requests`, record the outcome in `decisions`, with `afk: true` and the answer's `AFK-<n>` id when it says it is an AFK answer, clear `waits_for` if the answer ends the wait, commit, and continue. When the answer says a rewritten pull request branch holds no edits of the developer's, or once you have taken them, append `<pr>=<its current head>` to `pushed` and commit. |
| `instruction` | Follow it, as [Instructions from the developer](#instructions-from-the-developer) says. One to refresh a pull request or to send `prs-open` at your code head asks for a PR creator round, not new work: in PR, run [PR](#pr) steps 2 and 3, and in any other state do nothing for it. So does one saying the developer reviewed AFK decisions, once you have set each one's `afk` to `false` and committed, unless it changes one, which is a code change. |
| `merge-orchestrator-branch` | Merge as in [Merge the orchestrator branch](#merge-the-orchestrator-branch). If the merge moved the code head and the phase was in Verify or later, move back to Implement. |
| `fix-round` | Run the fix round below that matches it. |
| `move-back` | Move back as in [Moving back](#moving-back). |
| `park` | Finish or abandon the subagent step in progress, and start no gate, delegate or PR creator. End the leg with `waits_for` set to the reason. |

## Fix rounds

**Feedback on a pull request.** The developer's review, a failed check, or commits the developer made on a pull request branch.

1. Move back to Implement. Take each commit the developer made into the phase branch with `git cherry-pick -x <commit>`. For a developer's merge with hand edits, make an ordinary commit that gives those paths the merge's content. Then make any other fix on the phase branch, each in its own commit that touches only paths of the pull request the comment or check names. A fix that needs a lower pull request's code goes in that lower pull request.
2. Pass Verify and Review again for the new code head.
3. Follow [PR](#pr) steps 1 to 3. The `prs-open` answers the round.

**A pull request merged.** One that your pull requests depend on has merged, or the default branch moved. Follow [PR](#pr) steps 2 and 3. The phase stays in PR and no gate runs again.

**A conflict with the default branch.** The message names the conflicting paths, which you own, and the default branch commit. If the phase branch already contains that commit, send `prs-open` again. Otherwise move back to Implement, merge that commit into the phase branch with `git merge --no-ff`, resolve the conflict in your own paths, pass both gates again, and follow [PR](#pr) steps 1 to 3.

## Moving back

Commit what you have, stop the work that the change could invalidate, record the new state, and any failed check the `move-back` names in the evidence file. Then act on the state:

- **Implement.** Fix what is needed, then pass both gates again.
- **Plan**, after the planner revised the feature plan. Merge the orchestrator branch, update the phase plan against your entry, which may be unchanged, commit it, and move to Implement.
- **Spec**, after a roadmap update touched your phase. End the leg, waiting for a `move-back` to Plan.

## Instructions from the developer

The developer's instructions reach you only through the orchestrator. When one changes the phase's scope or a recorded decision, record it in `decisions` and commit before you start the work. When it conflicts with the feature plan, send a decision request as well, because only the planner changes the plan, and build only what the answer cannot change while the request is open. In Verify, Review, PR or Done, one that asks for a change to the code moves the phase back to Implement first.
