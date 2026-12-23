# New-model mode

Fit Foundry to a new model by cutting deep at once, working with the result for a
few days, and restoring only what turns out to be missed. The burden of proof is on
keeping text.

## Inputs

- **Model.** The new model's id.
- **Guidance.** Optional. A post, page or notes about the model. Read only what the
  user gives you, and do not search for more.

Stop when a trial is open, and offer its verdict instead.

## Steps

1. **Set up.** Create `$RUN` and `inventory.md` as in the retro's Collect step.
   Work on a new branch from `origin/main`. With guidance, have one subagent read it
   and write `$RUN/model-notes.md`: how the model behaves differently, what the
   source says to remove or change in prompts, and its advice on effort and model
   choice, each with a short quote. Without guidance, write "none given" there.
2. **Cut.** Spawn one subagent per package in the inventory, in the background, on
   the strongest model available, each with
   [`package-cutter.md`](package-cutter.md). Each edits only its own package.
3. **Check what was lost.** Give a fresh subagent the diff and the "Keep" list in
   `package-cutter.md`. It names every kept thing that was cut, and every remaining
   sentence that depends on text now gone. Put those right, along with the references
   outside each package that its cutter listed. It also names every item in
   `$RUN/cuts/*.json` whose `visible` is null although the developer would notice it.
4. **Propose model defaults.** Find every place a model is named:

   ```bash
   rg --hidden -n 'claude-(opus|fable|sonnet|haiku)-[0-9]|(Opus|Fable|Sonnet|Haiku) [0-9]' packages \
     --glob '!**/tests/**' --glob '!**/apm_modules/**' --glob '!**/apm.lock.yaml'
   ```

   Read the user's own `~/.claude/rules/pstack-models.md` and
   `~/.claude/rules/sstack-models.md` too. For each role, propose the model and
   effort that fits, from the notes and from what the role does. Change a rule
   written around the old model, such as when an exception applies, not only the id.
5. **Interview.** Write `$RUN/decisions.json` in the form
   [`sorter.md`](sorter.md) defines, with what each decision covers in `members`: the
   model defaults, each whole skill or role removed, and every cut the developer would
   notice, grouped so that one answer settles each group. Then follow the retro's
   Interview step. Show the word count before and after for each package. Put back
   every cut that is not agreed.
6. **Open the PR.** Follow "Changing Foundry" in `SKILL.md`. One draft PR holds the
   cut, the model defaults and a trial record of kind `new-model`, from
   [`trial-record.md`](trial-record.md). Its Changes section has one entry per group
   of cuts whose loss would show up in the same way, built from
   `$RUN/cuts/*.json`. The local settings are the agreed values for the user's own
   rule files. When p-stack changed, say in the PR that later
   `scripts/pstack_upstream.py sync` runs will conflict in the files it lists.

Tell the user to merge, reinstall and work as normal, and to run the verdict after
the record's `review_after_days`. Model defaults changed in the same batch as the
cut, so say that a problem might come from either.
