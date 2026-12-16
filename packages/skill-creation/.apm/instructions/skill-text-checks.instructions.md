---
description: "Checks for any edit to a SKILL.md: every tool, argument, field and path it names exists, peer skills are linked by a loadable path, and no rule left behind contradicts the edit."
applyTo: "**/SKILL.md"
---

# Skill text checks

Before you hand off an edit to a skill, check the whole file and the skills it links to:

- Every tool, argument, enum value, schema field, folder and file the text names exists in the form the text uses. Open the tool schema, model class or loader and confirm the name, the accepted values, whether a field is required and what type it takes. A step that needs a tool's output calls that tool.
- Link a peer skill by the path the skill loader resolves, as the sibling skills do, and confirm a moved skill still sits in a folder the loader lists.
- When a tool exists only in some contexts or can be switched off, say so as the sibling skills do, and give the fallback.
- When you rewrite, move or remove a sentence, keep every safety instruction it carried, and search the rest of the guidance for rules that now contradict the edit or depend on the text you removed.
- A default or a "skip if" never lets the skill skip a question the user must answer.
