# Trial records

A trial is a noticeable change that ships to `main`, runs in the developer's real
work and is then kept, partly undone or reverted. Its record is
`docs/trials/<YYYY-MM-DD>-<slug>.md` in Foundry, committed in the PR that makes the
change. A record is open while its `status` is `open`.

One batch runs at a time. A batch may hold several changes when each would show up
in a different place, so that a problem points at one of them. A new-model cut is
always its own batch. While a batch is open, other noticeable changes wait and
trusted changes still merge.

Write everything above `## Verdict` before the PR opens, so the result cannot
shape the test. Add the PR's own URL in a second commit once it has one.

```markdown
---
status: open
kind: workflow
pull_request: https://github.com/Samuel-Harris/foundry/pull/<number>
live_from: null
review_after_days: 5
baseline: 2026-11-20 to 2026-12-16
repos: owner/name, owner/name
---

# <What is being tried>

## Changes

### <Change>

- **What changed:** <today, and what happens instead>
- **Expected gain:** <what the developer or the numbers should show>
- **Signs of harm:** <incidents that would count against it>
- **To undo:** <files and headings, or the commit>

## Local settings

<Changes to files outside Foundry, such as `~/.claude/rules/sstack-models.md`, to
make when the trial goes live. "None" when there are none.>

## Verdict

Open.
```

`kind` is `workflow` or `new-model`. `baseline` is the earlier window the verdict
compares against, and `repos` are the repositories whose reviews it mines. `live_from` stays `null` until the developer has merged the PR and
reinstalled Foundry. Whoever learns that it is live sets the date and makes the
local settings. The date reaches `main` in the next PR that run opens.
