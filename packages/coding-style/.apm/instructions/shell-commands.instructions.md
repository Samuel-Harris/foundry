---
description: How to write commands for the agent's own shell tool on macOS, where the shell is zsh or bash 3.2 and the tools are BSD.
applyTo: "**/*"
---

# Shell commands

On macOS the shell tool runs zsh or bash 3.2, with BSD `sed`, `date` and `xargs`. A command written for a newer bash and GNU tools can fail, or exit 0 having done nothing.

- Write commands that work in both shells. Quote a pattern meant for the program, `--include='*.py'`. Loop over an array, `"${items[@]}"`. Write `${C}:refs/heads/x`, not `$C:refs/heads/x`.
- bash 3.2 has no `mapfile` or associative arrays.
- BSD `sed` has no `0,/re/` range and needs `-i ''`.
- A pipeline exits with its last command's status, so `git push ... | tail` hides a failed push. Use `set -o pipefail;` when an earlier step matters.
