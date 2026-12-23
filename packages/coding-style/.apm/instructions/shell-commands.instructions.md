---
description: How to write commands for the agent's own shell tool when the shell is zsh and the tools are BSD, as on macOS.
applyTo: "**/*"
---

# Shell commands

On macOS the shell tool runs zsh with BSD `sed`, `date` and `xargs`. A command written for bash and GNU tools can exit 0 having done nothing.

- An unquoted `$var` does not split into words. Loop over an array, `"${items[@]}"`, or use `bash -c '...'`.
- `:r`, `:h`, `:t` and `:e` straight after a variable name are modifiers. Write `${C}:refs/heads/x`, not `$C:refs/heads/x`.
- BSD `sed` has no `0,/re/` range and needs `-i ''`.
- A pipeline exits with its last command's status, so `git push ... | tail` hides a failed push. Use `set -o pipefail;` when an earlier step matters.
