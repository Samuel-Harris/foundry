---
name: design-skill
description: Design, draft, validate, and iterate on agent skills. Use when the user asks to create, design, improve, or test a skill, especially when the skill's goal, behaviour, triggers, location, or verification case need to be clarified before authoring SKILL.md.
---

# Design Skill

Turn a skill idea into a validated skill that behaves as the user agreed.

## Agree the design

Use the `deep-interview` skill to settle the skill's goal, triggers, behaviour, location, non-goals and at least one test case with pass/fail evidence. Use the `optimise-agent-config` skill to decide placement.

Do not draft while a material design decision is open: summarise the proposed design and ask the user to confirm it.

In a repository that deploys through APM, author the skill at `.apm/skills/<skill-name>/SKILL.md` unless the user chooses another location. The per-host directories are generated output; never edit them.

## Write the skill

- `name` equals the directory name, in lowercase words joined by hyphens.
- `description` is in the third person and says what the skill does and when to use it, with its trigger terms.
- For a manual-only skill, set `disable-model-invocation: true` and also say so in `description`, because some hosts ignore the key.
- Keep `SKILL.md` under 500 lines. Put long material in `references/`, one level deep, and repeatable or fragile operations in `scripts/`.
- Write each instruction as when-then: the condition and the exact action. Do not write `consider` or `as appropriate`.
- Each rule lives in the one skill that owns its subject; other skills link to it.
- A default or a "skip if" never skips a question the user must answer.
- Keep one canonical contract, and add no per-host wrapper directories, unless the user asks for compatibility or multi-target parity.
- Update every other skill, prompt or template that names what you changed in the same change.

## Validate

Run the repository's own artefact validator when it has one. Otherwise run the `optimise-agent-config` skill's `scripts/validate-artefacts.sh` from the project root. Do not use `apm compile --validate`: it inspects no skill.

Then give a fresh subagent only the drafted files and ask it to list every ambiguous instruction, undefined term and step it could not carry out. Fix what it finds before showing the draft. This review is read-only and needs no confirmation.

## Test with the user's approval

Ask the user whether to run a realistic subagent test or stop there and leave testing to them. Never run the test without that approval, and never invent the test case: ask for the scenario, inputs, target files or branches, and success evidence that are missing.

When approved, dispatch a fresh subagent with the prompt a normal user would write, including the real constraints and approval gates. Do not tell it that it is testing the skill. Judge the result yourself from the artefacts, git state and command output against the agreed evidence, and report pass or fail, side effects and recommended skill changes. Where the host cannot dispatch subagents, run the test inline and say so.
