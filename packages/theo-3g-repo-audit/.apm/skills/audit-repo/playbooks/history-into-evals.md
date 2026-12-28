### 5. History into evals

**Turn the failures that keep recurring into an eval, then raise its score.**

1. List this repository's sessions with
   [`../references/agent-history.md`](../references/agent-history.md). Split them into
   slices of similar size, not similar count, and give each to a subagent.
2. Each subagent collects failure cases: the user correcting the agent, the same
   error met again, work that was redone or reverted, a skill or tool used wrongly, a
   rule in `AGENTS.md` or `CLAUDE.md` that was ignored.
3. Cluster the cases. Keep a cluster that appears in at least three sessions.
4. For each cluster, write down the eval it would become: the task prompt, the
   starting state of the repository, the check that decides pass or fail, and which
   of the skills, tools, system prompt and instruction files you suspect.

**Findings:** one for each cluster. `before` is the number of sessions it appeared in
and the span of dates. `proposed` is the eval.

**Build:**

1. Build the eval in a simple test environment that carries the same skills, tools,
   system prompt and `CLAUDE.md` or `AGENTS.md` the real sessions had. Use the
   repository's or the host's eval harness when there is one.
2. Run it and confirm it fails the way real usage did. When it passes, either the
   failure is already fixed or the eval is wrong: find out which before going on.
3. Change the prompts, skills and tools to raise the score, with runs in parallel.
   Report the score before and after.
4. Open one draft PR with the eval and the changes that raised its score.
