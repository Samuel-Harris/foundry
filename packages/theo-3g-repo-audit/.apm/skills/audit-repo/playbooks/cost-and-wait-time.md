### 7. Cost and wait time

**Find everything that costs money or makes users wait, and let only the ideas that
survive a challenge through.**

When nothing is deployed and nothing is billed, the phase is not applicable.

1. Check the providers and the bills where you can: cloud cost tools, dashboards and
   usage exports the session can reach. Ask the user once for what you cannot reach,
   and carry on without it.
2. Dig through the codebase for repeated database trips, queries that fetch more than
   they use, missing caches, huge payloads, noisy logs, and jobs that run when nobody
   needs them. Give each area to its own subagent.
3. Measure each idea: the number of queries, the bytes, the duration, the runs in a
   month, the money.
4. When the ideas run out, ask a fresh subagent "how else can we trim database
   trips?" and go again. Stop when two rounds in a row find nothing worth shipping.

**Findings:** one for each idea that survived its challenger. `before` is the
measurement, with the monthly cost where a bill supports it.

**Build:** one small PR for each win. Watch each until CI is green and the review
comments are handled.
