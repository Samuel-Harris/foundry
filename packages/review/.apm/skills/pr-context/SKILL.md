---
name: pr-context
description: "Build a page of state charts (a Cursor canvas, or a private artifact page in Claude Code) that gives a pull request's reviewer the high-level picture, covering the behaviour the PR introduces and the system it is introduced into. Not a code review and no walkthrough of the diff. Use when asked for state charts, a big-picture overview, a high-level map or review context for a PR."
---

# PR Context

Build a page of state charts for one pull request, so its reviewer sees the behaviour
it introduces and the system it lands in before reading the diff. Change nothing in
the repository or on the PR.

## Sources

- The PR, diffed against its **own base branch**, which in a stack is the parent PR's
  branch. Without a PR number or URL, ask for one and stop.
- The open PRs below and above it in its stack.
- The Linear ticket it names and any architecture or feature map that links to. A map
  may live on an unmerged branch.

If the PR has no stateful behaviour, say this skill does not fit and stop. If nothing
says what system it lands in, ask where that design is written down.

## Rules

- **No review.** No verdict, findings or suggestions. Where the PR and a design
  document word a rule differently, show both and judge neither.
- **No code.** No function, class, module or file names. Name a table or a contract
  only when the reviewer will meet that name in the PR.
- **Two pictures.** Always show the surrounding system as well as the PR.
- **Cite sources.** Every chart and table names a source you read this session.

## Page

In order, leaving out what the PR does not need:

1. A title and a link to the PR.
2. One callout with the single idea the reviewer must hold.
3. The system the PR lands in: one end-to-end run, with the steps the PR touches
   outlined.
4. The existing state machines it depends on, from the design documents.
5. What the PR introduces: a state machine for each new thing with a life, and a
   decision flow for each new question with several outcomes.
6. Tables: what blocks what, how each failure surfaces and how far it reaches, what a
   crash at each point leaves behind and what recovers it, the PR's place in its
   stack, a vocabulary, and the design pages to hold the PR against.
7. The sources read.

Outline what the PR adds in the accent colour and leave everything else neutral. Dash
passive transitions, such as time passing or a crash. Explain both under the chart.
Keep a chart to about 20 arrows.

If a skill named `statechart` is available, use it to model each **new** state machine
and take the chart's states and arrows from its output. Keep a rule that breaks in the
model off the page and report it in the reply.

Pick the page by host:

- **Cursor:** read the `canvas` skill and paste
  [`references/state-chart.tsx`](references/state-chart.tsx) into the canvas, merging
  its `cursor/canvas` import into the canvas file's own.
- **Claude Code with the claude-artifacts tools:** publish a private artifact page with
  the charts as inline SVG.
- **Neither:** give Mermaid `stateDiagram-v2` and `flowchart` blocks and Markdown tables.

Look at the rendered charts and fix overlaps before you hand off. If the browser
refuses a local file, publish the page privately and open its address. If no tool can
show you the page, say the layout is unchecked.

## Reply

Link the page and name anything on it that sits close to a review, so the user can ask
for it to be removed. With `statechart`, add its Mermaid text and any rule that broke.
