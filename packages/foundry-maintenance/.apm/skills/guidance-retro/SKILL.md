---
name: guidance-retro
description: "Improve Foundry's own skills, agents and instructions from evidence. Mines GitHub PR reviews and the user's local Claude Code and Cursor transcripts for defects and for friction between the user and their agents, agrees every noticeable change with the user in an interview, then opens draft PRs. Also fits Foundry to a newly released model by cutting guidance it no longer needs and updating model defaults, and closes the live trials that test such changes. Run from a Foundry checkout. Use when asked for a guidance retro, to refresh or prune Foundry's guidance, to add or adapt to a new model, or for a trial's verdict."
---

# Guidance Retro

| Mode | Use when | Steps |
| --- | --- | --- |
| Retro | By default | This file |
| New model | The user names a newly released model | [`references/new-model.md`](references/new-model.md) |
| Verdict | The user asks how a trial went, or accepts your offer of one | [`references/verdict.md`](references/verdict.md) |

A **noticeable** change alters what agents ask, show, decide, skip or produce, or how
work is split between them. The user agrees each one. Every other change is
**trusted**: it is applied without asking.

`<skill>` below is this skill's directory. Run every command from the root of a Foundry
checkout; the scripts stop anywhere else.

**Check for an open trial first, in every mode.** A trial still waiting in a PR counts
as open too.

```bash
git fetch -q origin && git grep -l '^status: open' origin/main -- docs/trials
gh pr list --state open --json number,title,files --jq '.[] | select(any(.files[]; .path | startswith("docs/trials/"))) | "#\(.number) \(.title)"'
```

When `live_from` plus `review_after_days` has passed, offer the verdict before
anything else. When `live_from` is `null`, ask whether the trial has been merged and
installed, and if so put the date in the record in the first PR this run opens.
[`references/trial-record.md`](references/trial-record.md) defines trials.

## Inputs

- **Repositories.** One or more GitHub `owner/name` whose PR reviews to mine.
  Without one, ask for it and stop.
- **Projects.** Optional local checkouts whose transcripts to read, worktrees
  included. Without any, every project's transcripts are read.
- **Window.** Defaults to the 30 days ending today. `--since` is the first day and
  `--until` the day after the last (UTC).
- **GitHub access.** `gh auth status` must pass.

## Workflow

### 1. Collect

```bash
RUN=$(mktemp -d)
python3 <skill>/scripts/guidance.py inventory > "$RUN/inventory.md"
python3 <skill>/scripts/collect_transcripts.py --since <start> --out "$RUN/transcripts" [--project <checkout> ...]
python3 <skill>/scripts/collect_reviews.py --repo <owner/name> [--repo <owner/name> ...] --since <start> --out "$RUN/reviews"
```

Each collector writes a `summary.json` whose slice lists batch its output for
subagents. Leave the digests and timeline pages to them. `--project` can match another
checkout's folder: check `projects` in `transcripts/summary.json`, and rerun with a
narrower path if it did.

### 2. Mine

Spawn one background subagent per slice, up to 20 at once:

| Slices | Brief | Output | Model |
| --- | --- | --- | --- |
| `slices` in `transcripts/summary.json` | [`transcript-miner.md`](references/transcript-miner.md) | `$RUN/obs/t-<n>.jsonl` | fast |
| `timeline_slices` in `transcripts/summary.json` | [`friction-miner.md`](references/friction-miner.md) | `$RUN/obs/f-<n>.jsonl` | strongest available |
| `slices` in `reviews/summary.json` | [`review-miner.md`](references/review-miner.md) | `$RUN/obs/r-<n>.jsonl` | fast |

Fill each brief's `{{...}}` placeholders. `{{SLICE}}` is the slice's 0-based index. Then:

```bash
python3 <skill>/scripts/guidance.py route "$RUN"
```

Rerun the miner for every slice under `missing_slices` and, when more than a tenth of all
lines are rejected, the miners whose files hold them. Then route again.

### 3. Synthesise

Spawn these in the background on the strongest model available:

- one [`package-synthesiser.md`](references/package-synthesiser.md) per package in the
  inventory, with observations or not, plus one for `_unowned`, each writing
  `$RUN/candidates/<package>.json`;
- one [`workflow-proposer.md`](references/workflow-proposer.md).

`{{OBSERVATIONS}}` is `$RUN/routed/<package>.jsonl`, `{{OUTPUT}}` is the candidates
file, `{{TRIAL}}` is the open trial's record or `none`, `{{WINDOW}}` is the window and
`{{FOUNDRY}}` is the Foundry root.

### 4. Sort

```bash
python3 <skill>/scripts/build_report.py "$RUN" --format json > "$RUN/report.json"
```

Send a rejected candidate back to its author. Then give a fresh subagent, on the
strongest model available, [`sorter.md`](references/sorter.md).

### 5. Publish

```bash
python3 <skill>/scripts/build_report.py "$RUN" --format <html|canvas> > "$RUN/report.<html|canvas.tsx>"
```

It stops when a noticeable change is in no decision. Send the sorter that list.

- **Claude Code.** Publish `html` with the Artifact tool, icon `checklist`.
- **Cursor.** Write `canvas` as a canvas, following the host's canvas skill.
- **Elsewhere.** Give the user the path to `html`.

Give the link with the window, the source counts, the numbers of decisions and
trusted changes, and the coverage notes. Say that the page is for reference and the
interview covers everything they need to decide.

### 6. Interview

Read `packages/deep-interview/.apm/skills/deep-interview/SKILL.md` and run it on
`$RUN/decisions.json`, with these differences:

- Each decision is a topic, taken in order, and nothing else is. Measure how settled
  each one is, but do not show the scores.
- Open each with today's behaviour, the proposal, the one or two strongest pieces of
  evidence, what it could make worse and your recommendation. The user must be able
  to answer without opening the page.
- When an answer changes the proposal, restate it until you both mean the same thing.
- For a decision marked `trial`, agree what would count as harm.
- The spec it writes is `$RUN/decisions.json` with an `answer` on every decision:
  `{"verdict": "agreed" | "changed" | "declined", "note": "what was agreed"}`. Save
  after each answer.

A decision the user has not answered is not agreed: list it as left over and do not
apply it.

### 7. Change Foundry

Write `$RUN/report.json` again with the command from step 4, so that `trusted` no
longer holds anything the user was asked about. Then follow
[Changing Foundry](#changing-foundry) to open:

1. A draft PR with exactly the changes in `trusted`.
2. A draft PR with the agreed changes, stacked on the first. When any in it is marked
   `trial`, it carries a trial record. When a trial is already open, open this PR anyway
   and say in it that it waits for that verdict.

Write each agreed decision marked `major` as a brief in
`.foundry/briefs/<YYYY-MM-DD>-<slug>.md` instead: the problem with its evidence, the
agreed arrangement, what goes away, the smallest version worth trying, how a trial
would judge it, and open questions. Do not build it.

Publish the page again with the answers on it. Reply with the PR links, the brief
paths, what was declined and the `$RUN` path. The folder holds transcript and review
text, so say that the user can delete it.

## Changing Foundry

- Work on a new branch from `origin/main`, or from the first PR's branch for a stacked
  one. Follow Foundry's `AGENTS.md`.
- Apply the wording the user agreed, and update whatever it makes redundant,
  contradictory or stale, including READMEs, docs and tests.
- Run `python3 scripts/versioning.py bump`, with `--base <parent branch>` for a
  stacked PR, so its packages rise above the parent's.
- Run `bash tests/structural/run-tier1.sh` and the changed packages' own tests.
- Open every PR as a draft. Never merge one, or reinstall Foundry for the user.
