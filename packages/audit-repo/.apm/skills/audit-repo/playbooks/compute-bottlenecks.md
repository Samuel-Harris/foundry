### 1. Compute bottlenecks

**Find where agents ran short of CPU, RAM or machines, so more of them can run in
parallel.** This phase owns contention, kills and stalls. How long a healthy command
takes belongs to phase 2.

1. Extract this repository's tool calls as
   [`../references/agent-history.md`](../references/agent-history.md) describes. Record
   the machine's cores and memory. Only a harness that records tool results can show
   a failure.
2. Count, with one script over every session:
   - processes that were killed or ran out of memory: exit code 137, `Killed`,
     `ENOMEM`, heap or out-of-memory errors;
   - timeouts, and disks that filled up;
   - stalls, where the machine slept or hung while agents worked;
   - agents running at the same time that fought over a port, a lock, a container, a
     database or a cache;
   - the user or an agent limiting how many agents run because the machine could not
     take more;
   - whole builds, installs or test suites run where a part would have done, and the
     same setup repeated in each worktree.
3. Group the hits by cause. For each cause, total the occurrences and the time lost.
   Use a subagent only to look into a cause.
4. Trace each cause into the codebase and the workflow: test and build
   configuration, caching, worktree setup, containers, hooks, the machine's own
   settings.
5. Reproduce the worst ones now, where that is safe, and record peak memory, CPU time
   and wall time.

**Findings:** one for each cause, with the change to the code or the workflow that
removes it. `before` is occurrences and time lost in the window.
