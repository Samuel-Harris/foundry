### 6. Faster CI

**Make CI at least 2x faster. Aim for 4x.**

1. Take a baseline from the last 30 days of runs of each workflow that runs on pull
   requests. On GitHub:
   - List runs with `gh run list --created <range> --limit 1000`, in date windows
     small enough that each returns fewer than 1,000, since a search stops there.
   - Take wall time from successful first attempts, leaving out skipped runs: the
     number of runs, the median and the 90th percentile.
   - For job times, queue time and the job on the critical path, sample about 60 runs
     of each workflow spread over the window, with
     `gh api repos/<owner>/<name>/actions/runs/<id>/jobs`.
   - Report the last week separately, to catch a recent slowdown.
2. Find places to break things up and run them in parallel: jobs that wait on each
   other without needing to, tests that are not split across runners, setup repeated
   in every job, missing or badly keyed caches, a check that a later job repeats,
   jobs that run when the paths they cover did not change, and steps on the critical
   path that could move off it.
3. For each change, check whether the step is shared with a deploy workflow, and
   work out the critical path again with the change applied, since another job may
   now be the longest. Replay a proposed path filter against the files of each pull
   request in the window. When the changes together do not reach 2x, say so and give
   the limit they do reach.
4. When CI runs on stock GitHub Actions runners or something similarly slow, evaluate
   faster platforms such as Blacksmith and Depot, with their price. Standard runners
   are free for a public repository, so report time only there. When a price cannot
   be read, give runner hours and say so.

**Findings:** one for each change. Each states:

- the immediate improvement, as `2m31s → 1m54s (25% reduction)`;
- the estimated 30-day saving in time and cost, as
  `852 hours → 205 hours (~$85 saved)`;
- the risk of merging it.

**Build:** measure the after number from a real CI run on the PR.
