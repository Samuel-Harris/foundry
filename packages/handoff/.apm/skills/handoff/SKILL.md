---
name: handoff
description: Create a comprehensive AI context handoff document for long-running sessions. Use when the user asks for a handoff, a context handoff, or a session summary to continue work in a fresh session.
disable-model-invocation: true
---

# Handoff

Write a document from which a fresh agent, with none of this conversation, can continue the work. Cover the objective and current status, decisions with their reasons, files changed, work done and in progress, gotchas, open questions and blockers, and links to tickets, specs and earlier handoffs.

- Mark priorities `[HIGH]`, `[MEDIUM]` or `[LOW]`.
- Point to code in the repository as `path:line` instead of copying it.

Save it as `.foundry/handoffs/YYYY-MM-DD_HH-MM-SS_<brief_description>_handoff.md`, with the local time from `date`, and put the same time in the document.

Reply with the complete document, a one-sentence summary of where the work stands, and the file's path.
