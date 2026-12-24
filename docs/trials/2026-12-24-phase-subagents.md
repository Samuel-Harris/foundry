---
status: open
kind: workflow
pull_request: https://github.com/Samuel-Harris/foundry/pull/137
live_from: null
review_after_days: 7
baseline: 2026-11-23 to 2026-12-22
repos: Samuel-Harris/foundry
---

# sam-mode phases run as subagents of the orchestrator

`sam-mode` ran each phase as a main Claude Code session in its own tmux pane. It now
runs each phase as a background subagent that the orchestrator starts. The spec
writer, the orchestrator and the planner stay main sessions.

The developer chose to start this while the Opus 5.6 trial
(`2026-12-23-opus-5-6.md`) is still open, against the rule of one batch at a time.
Both trials change how a phase runs, so a phase incident in the overlap may belong to
either. The verdict of each says which incidents it could not attribute.

## Changes

### Phases run as subagents

- **What changed:** the launcher started one main session for each phase, in its own
  pane, and the orchestrator and the phase exchanged cross-session messages. The
  orchestrator now starts a phase agent with the Agent tool, in the background, for
  each leg of a phase: its start, and each later message that needs work. The
  launcher only creates and removes the phase's worktree. A leg reads the phase's
  status file, works until the phase must wait, commits, and ends with a report that
  carries its messages. The phase agent still starts its own delegates, verifier,
  reviewers and PR creator. The orchestrator sends a message to a running leg with
  `SendMessage`, and to an ended phase in the brief of a fresh leg.
- **Expected gain:** one pane to watch during the build, the orchestrator's. The
  orchestrator hears that a leg ended when it ends, not at the next tick. The
  handbooks lose pane placement, stall detection, session replacement and the
  `stop` message for phases.
- **Signs of harm:** the orchestrator relaunches for a full context more than once in
  a feature, or cannot relaunch because a leg is always running. A leg ends without
  reaching a wait or a committed state, more than twice. A phase agent fails to
  start or to hear from its own subagents, once. A fresh leg repeats or contradicts
  work the status file records, more than once. A permission prompt from a phase
  agent is lost or blocks the orchestrator unseen, once.
- **To undo:** `packages/s-stack/`, apart from the changes the Opus 5.6 trial made
  there.

### The developer reaches a phase only through the orchestrator

- **What changed:** the developer could type into a phase's pane, approve its
  permission prompts there, and watch it work. A phase agent has no pane. The
  developer tells the orchestrator, which passes it on as an `instruction`, and
  reads progress on the status board. Two phases can no longer message each other;
  an interface question between them is a decision request.
- **Expected gain:** every instruction and decision passes through one place and is
  recorded there.
- **Signs of harm:** the developer wants to steer or inspect a running phase and
  cannot, more than twice. An instruction given to the orchestrator reaches the
  phase changed or late, more than once.
- **To undo:** the same files as the change above.

## Local settings

In `~/.claude/rules/sstack-models.md`, rename the `phase session` line to
`phase agent`, keeping its model.

## Verdict

Open.
