### 8. Useless test purge

**Sort every test into keep, trim or delete, with numbers before and after.**

1. Take a baseline: total test time, CI wall time, and how often CI failed for no
   good reason in the last 30 days, counted as runs that passed when rerun on the
   same commit.
2. Tell the user how long ten runs of the full suite will take, then run them and
   record every test whose result changed between runs. When the suite cannot run
   here, find the flaky tests in CI history and say so in the coverage notes.
3. Go through the CI failures in real PRs over the last 30 days, and through this
   repository's agent history
   ([`../references/agent-history.md`](../references/agent-history.md)). Mark each test
   that caught a mistake or prevented a regression as a good test. Good tests are
   kept.
4. Give the remaining tests to a swarm of small, cheap subagents that mark each one
   keep, trim or delete. Delete a test that cannot fail, repeats what the types
   already prove, tests the framework instead of this code, or checks that a removed
   feature is still gone.

**Findings:** one for the delete list, one for the trim list and one for the flaky
tests, each with the number of tests and the test time it accounts for. The delete
list is gated: show it in full.

**Build:** one draft PR for the whole purge, with the baseline numbers before and
after. When CI wall time did not drop, find what is holding it up and report that as
a new finding.
