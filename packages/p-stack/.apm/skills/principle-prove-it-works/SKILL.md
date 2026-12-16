---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done. Verify against the real artefact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
disable-model-invocation: true
---

# Prove It Works

Verify every output by checking the real thing directly: run the feature, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, cached output, "it compiles") do not count. When a check fails, suspect the observation method before the system.

Code that calls an external service is unproven until it has made one real call, or replayed a recorded real response, against the endpoint and fields it uses. A UI change is unproven until it has run in a browser. A sentence in a PR description or reply is unproven until you have checked it against the branch. Say which of these you could not run.

A verdict over a set (every column, file, source or account that can hold the answer) checks every member. Otherwise name the members you checked and say the verdict covers only those.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, and commit it only when the trail must be auditable later.
