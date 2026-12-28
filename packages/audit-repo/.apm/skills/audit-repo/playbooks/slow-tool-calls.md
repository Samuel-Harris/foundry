### 2. Slow tool calls

**Answer three questions: where were tool calls slow, how much time went on waiting,
and what can be 10x faster?**

1. Extract this repository's tool calls as
   [`../references/agent-history.md`](../references/agent-history.md) describes.
2. Take the time agents waited on tools: elapsed time less the waits for a person and
   the stalls, which the reference tells you to report separately. Where a harness
   records no timestamps, count its calls and say in the coverage notes that it has
   no durations.
3. Group the calls by tool and, for shell commands, by the slow program inside the
   command, such as the test runner, an install, a commit or a poll. Agents write
   long compound commands, so match on patterns, and confirm each group's median on
   commands that hold only that step. For each group record the count, total time
   waited, median and longest.
4. Report the total time waited, and take the groups that account for most of it.
5. Time each of those now, where it is safe to run.
6. For each, look for the 10x: a narrower target, a cache, a faster tool, a hook that
   runs on every edit, a slow MCP server, output so long that agents re-read it, or a
   missing script that makes agents rediscover the command each session.

**Findings:** one for each group with a credible fix. `before` is the count and the
time waited. `expected` is the time after, with the reason to believe it.
