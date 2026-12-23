# Verdict mode

Close the open trial. Specific incidents and the developer's own judgement settle it.
The numbers rarely do, because the work differs from week to week.

## Steps

1. **Read the record.** It is the file in `docs/trials/` whose `status` is `open`.
   With none, say so and stop.
2. **Fix the live date.** When `live_from` is `null`, find when the trial reached
   the user's sessions. Their install is `~/.apm/apm.lock.yaml`: the trial is live
   once it holds a version of each changed package at or above the trial's, and the
   file's modification time is when they last installed. When a later install hides
   the date, ask the user. When it is not live, say what is left to do and stop.
3. **Collect both windows** into separate run folders, with the retro's collectors.
   Take the repositories and the baseline window from the record. For the trial,
   `--since` is the day after `live_from`. Pass `--started-in-window` to
   `collect_transcripts.py` for both, because a session started before the trial still
   holds the old guidance. It leaves out Cursor sessions, which record no times.
4. **Find incidents.** Mine the trial window as in the retro's Mine step. Then give one
   subagent the record and the findings. For each change it lists the incidents that
   match its signs of harm or its expected gain, with quotes, and says whether the same
   thing already happened in the baseline digests and whether another change in the batch
   could be the cause.
5. **Compare numbers.** From each `transcripts/summary.json`, take each count in
   `signals` per 100 messages, where messages are `user` plus
   `user, while the agent worked`. From each `reviews/summary.json`, take comments
   per PR. When the `claude-code-cost-review` skill is available, use it for cost per
   session. Give the number of sessions beside each figure, and say what else
   changed between the windows.
6. **Interview.** Follow the retro's Interview step, one decision per change. Give
   what was expected, the incidents for and against, the numbers that bear on it and
   your recommendation: keep, restore part, revert, or run longer. For a new-model
   cut, recommend restoring only text whose absence caused an incident, in the
   shortest form that would have prevented it.
7. **Close.** Follow "Changing Foundry" in `SKILL.md`. One draft PR restores or
   reverts what was agreed, writes the answers and their reasons under
   `## Verdict`, and sets `status: closed`. When anything runs longer, the record
   stays open with a new `review_after_days`. List local settings to change back.
