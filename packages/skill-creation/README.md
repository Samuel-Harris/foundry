# skill-creation

Design, draft, validate and iterate on agent skills.

## What it installs

| Primitive | Name | Purpose |
| --- | --- | --- |
| Skill | `design-skill` | Design, draft, validate, and iterate on agent skills. |
| Instruction | `skill-text-checks` | Checks for any edit to a `SKILL.md`: named tools, arguments, fields and paths exist, peer skills are linked by a loadable path, and no rule left behind contradicts the edit. |

## Depends on

- `deep-interview`
- `repo-maintenance`

## Install

```bash
apm install Samuel-Harris/foundry/packages/skill-creation#v0.1.0 --target cursor,claude,copilot
```

## Targets

Deployed to `cursor`, `claude` and `copilot`.
