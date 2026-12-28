### 1. Keep agent history

**History that is deleted cannot be audited.** Every later history phase reads what
this one finds.

1. Read [`../references/agent-history.md`](../references/agent-history.md).
2. For Claude Code and for Cursor, record whether it is installed, the retention it
   is configured for and in which file, the evidence of loss the reference names,
   for this repository and for the machine, and the number of sessions for this
   repository.
3. List every other code agent the machine shows signs of as `not checked`.
4. Add to the coverage notes the window of history that survives, and that other
   machines need their own run.

**Findings:** one for each harness that is set to keep, or defaults to keeping, less
than 180 days, or that has lost history. For a harness with no retention setting,
the reference says when to report. `proposed` is the exact
settings diff. `worse` is the disk space it will use, estimated from the current
size of the history folder.

**Build:** the settings live outside the repository, so there is no PR. Show the diff
again, apply it when the user approves, then read the file back.
