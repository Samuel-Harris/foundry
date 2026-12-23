---
name: deep-interview
description: Socratic deep interview with mathematical ambiguity gating before autonomous execution. Use when the user has a vague idea and wants thorough requirements gathering, says "interview me" or "don't assume", or the task is too complex to jump straight to code. Do NOT use when the user has a specific request with file paths and acceptance criteria, already has a plan file, or says "just do it".
---

# Deep Interview

Interview the user until ambiguity is at or below the threshold (default 20%), then write the spec. Do not start execution before then unless the user chooses to exit early; warn them if ambiguity is still above the threshold.

- Ask one question at a time, with suggested options and room for a free-text answer. Use the host's structured-question tool where there is one.
- Aim each question at the dimension with the lowest clarity score. Expose assumptions rather than collecting features.
- Before the first question, check read-only whether the idea changes existing code. If it does, map the relevant areas first, and cite what you found in the questions you ask. Never ask the user for a fact the code answers.
- Before the gate passes, challenge the user's framing at least once: what if the opposite were true, what is the simplest version that would do, what is this thing really. When the score stalls, reframe the gap instead of asking about it again.
- If the user says stop, cancel or abort, stop at once and save the interview as it stands.

## Scoring

After each answer, score each dimension's clarity from 0.0 to 1.0, then show the user the scores, the ambiguity and what is still unclear.

- Greenfield: `ambiguity = 1 - (goal × 0.40 + constraints × 0.30 + criteria × 0.30)`
- Brownfield (changing or extending existing code): `ambiguity = 1 - (goal × 0.35 + constraints × 0.25 + criteria × 0.25 + context × 0.15)`

`criteria` is how testable the success criteria are. `context` is how well the existing system is understood.

## Spec

Write it to `.foundry/interviews/{timestamp}_{slug}_interview.md`, with the timestamp from `date '+%Y-%m-%d_%H-%M-%S'`. Title it `# Interview: {title}` and use these `##` sections:

- **Metadata**: rounds, final ambiguity score, threshold, greenfield or brownfield, and status (`PASSED` or `BELOW_THRESHOLD_EARLY_EXIT`)
- **Goal**
- **Constraints**
- **Non-Goals**
- **Acceptance Criteria**: a checklist of testable criteria
- **Assumptions Exposed & Resolved**
- **Technical Context**
- **Interview Transcript**: every question and answer, with the ambiguity after each
