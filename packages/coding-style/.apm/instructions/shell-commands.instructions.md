---
description: How to write commands for the agent's own shell tool when the shell is zsh and the tools are BSD, as on macOS.
applyTo: "**/*"
---

# Shell commands

On macOS the shell tool runs zsh, and `sed`, `date` and `xargs` are the BSD versions. A command written for bash and GNU tools can exit 0 having done nothing.

- An unquoted `$var` does not split into words in zsh. Put a list in an array and loop over `"${items[@]}"`, pipe it to `xargs`, or run the snippet with `bash -c '...'`.
- `:r`, `:h`, `:t` and `:e` straight after a variable name are zsh modifiers, so `$C:refs/heads/x` loses text. Write `${C}:refs/heads/x`.
- BSD `sed` has no `0,/re/` range and needs `-i ''`. Read the file back after a `sed` edit.
- A pipeline exits with its last command's status, so `git push ... | tail` hides a failed push. Do not pipe a step whose failure matters, or start the command with `set -o pipefail;`, and chain steps with `&&`.

After a loop or a multi-file command, check it acted on as many items as you expected, such as the number of tests run or refs pushed, before you record the result.
