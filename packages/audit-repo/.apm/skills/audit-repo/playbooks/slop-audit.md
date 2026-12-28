### 4. Slop audit

**Read every file, and make a second agent prove the code is needed.** Leave no
stone unturned.

1. Search the web for real examples of the junk LLMs add to codebases and write a
   catalogue to `$RUN/slop-catalogue.md`. It covers at least: tests that cannot fail,
   wrappers that do nothing, comments that repeat the code, "legacy" support nobody
   needs, handling for cases that cannot happen, and the same logic written three
   times.
2. List every source and test file with `git ls-files`, leaving out generated files,
   vendored code, fixtures and lockfiles. Prose that is the product, such as skills
   or prompts, counts as source. Split the list into slices and give each to a finder
   subagent, which reads every file in its slice in full against the catalogue. No
   sampling. Each finder returns the files it read; compare that with the list and
   send out again whatever was missed.
3. Give every candidate to a defender subagent whose job is to prove the code is
   needed. It checks configuration, entry points, build scripts, dynamic loading,
   and anything other people install or fork, not only imports.
4. Merge duplicates so that each line is counted once.

**Findings:** one for each type of slop in each area of the codebase, with where it
is, how many lines can go and the risk. Each is gated, since it deletes code. Report
every real bug found along the way as its own finding.

Add to the coverage notes the number of files listed and the number read.
