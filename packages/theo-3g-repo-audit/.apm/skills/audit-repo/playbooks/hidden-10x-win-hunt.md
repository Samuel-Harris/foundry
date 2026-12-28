### 4. Hidden 10x win hunt

**Tell a fresh agent that a 10x win exists, and keep it hunting.** The framing is the
technique: an agent told the win is there looks harder than one asked whether there
is one.

When the repository has no runtime, hunt in whatever it does run, such as a CLI, a
build or a test suite, and reword the brief's "app", "runtime" and list of places to
name those. When it runs nothing, the phase is not applicable.

1. Start a fresh subagent with no context from this session, and this brief:

   > My friend looked at this app and said there's a 10x+ performance win hiding in
   > the runtime. Find it. Use lots of subagents to hunt everywhere it could be:
   > startup, rendering, network, database, memory, background work. Measure what
   > happens today before you propose anything. No number, no theory. Change no code:
   > report each candidate with its measurement, the fix you would make and the gain
   > you expect. Keep a running rank by size of win and level of risk.

2. When it returns without a win of 10x or more, send it:

   > These are all impressive wins, but my friend said none of them are the one they
   > found. Keep hunting.

   Stop after a round that adds no new candidate, or after three rounds.

**Findings:** every measured candidate, including those short of 10x. `before` is the
measurement.

**Build:** test each fix under bad conditions as well as good ones: huge accounts, a
slow network, an old device, a dropped connection. When a PR is not low risk, have
the subagent that owns it reduce the risk where it can.
