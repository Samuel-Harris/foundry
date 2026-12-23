# PR creator commands

The script the PR creator runs. `handbooks/pr-creator.md` says when to run each command and what to do with each output. Copy the block at the end of this file, exactly as it stands, into a file outside the repository, such as `pr.sh` in your scratch directory. Set its parameter lines once, then run it with `bash` from a worktree of the repository. It needs bash and git 2.43 or later.

```text
OWN=<own branches> PUSHED=<pushed heads> bash pr.sh refresh <phase branch> <default branch> <spec> [<commit> ...]
OWN=<own branches> MERGED=<merged branches> PUSHED=<pushed heads> bash pr.sh prove <orchestrator branch> <phase branch> <default branch> <spec> ...
```

`<orchestrator branch>` is the local branch, never `origin/<orchestrator branch>`, which may lag or not exist.

## The parameters

The feature plan's Repositories table row for the phase's repository names the generated files, the command that regenerates them and the regenerate commit's subject. The script's first lines hold them. The values shown are Foundry's.

| Parameter | Holds |
| --- | --- |
| `REGEN` | The regenerate commit's subject, as a `git --grep` pattern |
| `GEN` | An exclude pathspec for each wholly generated file |
| `LINES` | An exclude pathspec for each file in which some lines are generated |
| `LINES_IN` | The pathspec those files match |
| `GEN_LINE` | A generated line, as an extended regular expression |

A repository with no generated files sets `GEN=()` and `LINES=()`, sets `LINES_IN` to a path that does not exist, and sets `REGEN` and `GEN_LINE` to patterns that nothing matches. The script also matches each path as a bash pattern, in which `*` matches `/` too.

| Variable | A comma-separated list of |
| --- | --- |
| `OWN` | Every pull request branch of this phase, earlier rounds' and merged ones included |
| `MERGED` | The phase's pull request branches that have merged into the default branch |
| `PUSHED` | `<branch>=<sha>` for each branch of this phase that has been pushed: the last `RECORD` line, without the word `RECORD`, exactly as printed. A branch may appear more than once, and its last entry counts as its recorded head. |

## Specs

Both commands describe a pull request as `<pr>:<base>[:<open deps>[:<merged deps>]]`.

- `<pr>` is the pull request's branch.
- `<base>` is the branch the pull request targets on GitHub: the parent's branch when it is stacked, otherwise the default branch.
- `<open deps>` lists, with commas, the branches of the open dependencies merged into a pull request that targets the default branch.
- `<merged deps>` lists the branches of dependencies that have merged into the default branch, squash-merged or not. Their branch refs must stay, because they keep those commits out of the pull request's own commits.

| Spec | Pull request |
| --- | --- |
| `pr1:main` | No open dependency |
| `pr2:pr1` | Stacked on `pr1` |
| `pr3:main:pr1,pr2` | Targets `main` and carries `pr1` and `pr2` |
| `pr2:main::pr1` | `pr1` was squash-merged into `main` |

The default branch always resolves to `origin/<default>`. A branch in `OWN` resolves to the local branch when that holds `origin/<branch>`, so a child reads its parent's unpushed head. Any other branch resolves to `origin/<branch>`.

## What the commands do

- **Phase commits** are the non-merge commits on the phase branch's first-parent line that the default branch lacks. A pull request's commit matches a phase commit by hash or by the `(cherry picked from commit <sha>)` line that `git cherry-pick -x` writes, never by content.
- **A shared path** is one that commits other than phase commits also changed, or that two pull requests of the phase change. It takes only the phase commits the pull request carries, replayed as they were first made. An **owned path** takes the phase tip's version.
- `refresh` runs in the branch's worktree. It carries the given commits onto the branch, sets each of the pull request's paths to the phase's content on its base and open dependencies, and records any change as one merge commit whose message ends with `(s-stack refresh)`. It runs no hook. It prints `merged <commit>` or `up to date with <tips>`. A stop prints `STOP` lines, leaves the branch where it started and exits 1.
- `prove` checks that the listed pull requests together hold exactly the phase, that none contains `.foundry/`, that every pull request holding a path lies in one dependency chain, and that no developer commit would be reverted. It prints each pull request's hand-written diff size, then `EQUAL` and `RECORD <branch>=<sha>,...` and exits 0, or `FAIL` lines and `NOT EQUAL` and exits 1.

The proof assumes that the phase merges the orchestrator branch with `git merge --no-ff`, that the orchestrator commits nothing outside `.foundry/`, and that the phase's own commits sit on its first-parent line.

## The script

```bash
set -f                                                  # a path such as app/[id]/page.tsx is never a glob
cd "$(git rev-parse --show-toplevel)" || exit 1
IFS=$'\n'                                               # paths with spaces survive every loop
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.quotePath GIT_CONFIG_VALUE_0=false
REGEN='^chore(s-stack): regenerate generated files$'
GEN=(':(exclude)*apm.lock.yaml')
LINES=(':(exclude)*apm.yml') LINES_IN='*apm.yml'
GEN_LINE='^version: '
MARK='^(s-stack refresh)$'
mine_b() { [[ ",${OWN:-}," == *",${1#origin/},"* ]]; }
ref() {
  local b=${1#origin/}; git rev-parse -q --verify "refs/remotes/origin/$b" >/dev/null || { mine_b "$b" && echo "$b" || echo "origin/$b"; return; }
  [ "origin/$b" != "${D:-}" ] && git rev-parse -q --verify "refs/heads/$b" >/dev/null && git merge-base --is-ancestor "origin/$b" "refs/heads/$b" && mine_b "$b" && echo "$b" || echo "origin/$b"
}
not() { local d r; for d; do r=$(ref "$d"); git rev-parse -q --verify "$r^{commit}" >/dev/null && echo "^$r"; done; }
own() { local pr=$1; shift; git rev-list --reverse --no-merges "$pr" $(not "$@") --invert-grep --grep="$REGEN"; }
only_lines() { git diff -U0 "$1" "$2" -- "${3:-$LINES_IN}" | grep -E '^[-+]' | grep -v -E '^(\+\+\+|---) ' | grep -v -E "^[-+]${GEN_LINE#^}"; }
same() { git diff --quiet "$1" "$2" -- . "${GEN[@]}" "${LINES[@]}" ':(exclude).foundry' && [ -z "$(only_lines "$1" "$2")" ]; }
gen_as() { awk -v re="$GEN_LINE" 'NR == FNR { if ($0 ~ re) g[++n] = $0; next } $0 ~ re && i < n { print g[++i]; next } { print }' "$1" "$2"; }
is_gen() { local p; for p in "${GEN[@]}"; do [[ $1 == ${p#':(exclude)'} ]] && return 0; done; return 1; }
resolve() {
  local f d; d=$(mktemp -d)
  for f in $(git diff --name-only --diff-filter=U); do
    if is_gen "$f"; then git checkout --ours -- "$f" && git add -- "$f" && continue
    elif [[ $f == $LINES_IN ]] && git show ":2:$f" > "$d/o" 2>/dev/null && git show ":3:$f" > "$d/t" 2>/dev/null; then
      git show ":1:$f" > "$d/b" 2>/dev/null || : > "$d/b"
      gen_as "$d/o" "$d/b" > "$d/b2" && gen_as "$d/o" "$d/t" > "$d/t2" && git merge-file -q "$d/o" "$d/b2" "$d/t2" && cat "$d/o" > "$f" && git add -- "$f" && continue
    fi
    echo "STOP $f conflicts outside generated content"; rm -rf "$d"; return 1
  done; rm -rf "$d"
}
apply_c() {
  local c=$1; shift
  git diff-tree -r --quiet "$c^" "$c" -- "$@" && return 0
  git diff-tree -p --binary "$c^" "$c" -- "$@" | git apply --index --3way --whitespace=nowarn 2>/dev/null ||
    { [ -n "$(git ls-files -u)" ] && resolve; } ||
    { echo "STOP $(git log -1 --format='%h %s' "$c") does not apply"; echo "STOP ${1#':(literal)'} is a shared path, so the stop is permanent: no merge or commit on the phase clears it, and it needs a decision"; return 1; }
}
merge_in() {
  local t; for t; do
    git merge -q --no-ff --no-commit "$t" >/dev/null 2>&1; git rev-parse -q --verify MERGE_HEAD >/dev/null || continue
    { [ -z "$(git ls-files -u)" ] || resolve; } && git commit -q --no-verify -m base || return 1
  done
}
at() { tmp=$W/tree; git worktree add -q --detach "$tmp" "$1" && cd "$tmp"; }
done_at() { cd "$1" && git worktree remove --force "$tmp"; }
list() { echo "$1" | tr , '\n' | grep .; }
paths() {
  local c e x; for c; do for e in $(git diff-tree --no-commit-id --no-renames --name-status -r "$c" -- . ':(exclude).foundry'); do
    x=${e#*$'\t'}
    if is_gen "$x"; then [ "${e%%$'\t'*}" = D ] || continue
    elif [[ $x == $LINES_IN ]]; then [ -n "$(only_lines "$c^" "$c" ":(literal)$x")" ] || continue; fi
    echo "$x"
  done; done | sort -u
}
ver() {
  local e; e=$(git ls-tree "$1" -- ":(literal)$2"); [ -n "$e" ] || { echo none; return; }
  e=${e%%$'\t'*}; [[ $2 == $LINES_IN ]] || { echo "$e"; return; }
  echo "${e%% *} $(git cat-file blob "${e##* }" | grep -v -E "$GEN_LINE" | git hash-object --stdin)"
}
pairs() {
  git log -z --no-merges --format='%H%n%B' "$@" | tr '\0' '\036' | awk 'BEGIN { RS = "\036" } NF { p = ""
    n = split($0, l, "\n"); for (i = n; i > 1; i--) if (l[i] ~ /^\(cherry picked from commit [0-9a-f]+\)$/) { p = " " substr(l[i], 28, length(l[i]) - 28); break }; print $1 p }'
}
ids() { pairs "$@" | tr ' ' '\n'; }
matched() { awk 'NR == FNR { a[$1]; next } $2 in a { print $1 }' "$1" "$W/named" > "$W/m"; cat "$W/m" >> "$1"; }
setup() {
  local first; PH=$1 D=origin/${2#origin/}; D=$(ref "$2") W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; first=$(git rev-list --first-parent "$PH" "^$D" | tail -1)
  S0=$(git rev-parse "${first:-$D}^" 2>/dev/null || git rev-parse "$D")
  git rev-list --first-parent --no-merges "$PH" "^$D" > "$W/fp"; : > "$W/named"
  [ ! -s "$W/fp" ] || pairs --no-walk=unsorted --stdin < "$W/fp" | awk 'NF == 2' > "$W/named"
}
refs() { local b; for b in $(list "$1"); do ref "$b"; done; }
accounted() {
  ids "$@" "$D" "^$S0" | sort -u > "$W/acc"; matched "$W/acc"
}
unacc() {
  local t; t=$(git rev-list --first-parent --no-merges "${2:-$PH}" "^$D" -- ":(literal)$1"); [ -n "$t" ] || return 1
  [ -n "$(echo "$t" | grep -v -x -F -f "$W/acc")" ]
}
foreign() { [ -n "$(git rev-list --no-merges "$PH" "^$D" -- ":(literal)$1" | grep -v -x -F -f "$W/fp")" ]; }
held() { [ -n "$(git rev-list --first-parent --no-merges "$2^" "^$D" -- ":(literal)$1" | grep -x -F -f "$W/acc")" ]; }
shared() { foreign "$1" || unacc "$1"; }
put() {
  local x=$1 e m s; e=$(git ls-tree "$2" -- ":(literal)$x")
  [ -n "$e" ] || { git update-index -q --force-remove -- "$x"; rm -f -- "$x"; return 0; }
  e=${e%%$'\t'*}; m=${e%% *}; s=${e##* }
  if [[ $x == $LINES_IN ]] && git show ":0:$x" > "$W/cur" 2>/dev/null; then
    git cat-file blob "$s" > "$W/new"; s=$(gen_as "$W/cur" "$W/new" | git hash-object -w --stdin)
  fi
  git update-index --add --cacheinfo "$m,$s,$x" && git checkout-index -f -- "$x"
}
overlay() {
  local x c; : > "$W/mine"; [ $# = 0 ] || ids --no-walk=unsorted "$@" > "$W/mine"; matched "$W/mine"
  for x in $(paths "$@"); do
    if shared "$x"; then
      for c in $(git rev-list --reverse --first-parent --no-merges "$PH" "^$D" -- ":(literal)$x"); do
        grep -q -x -F "$c" "$W/mine" || continue; apply_c "$c" ":(literal)$x" || return 1
      done
    else put "$x" "$PH" || { echo "STOP $x cannot be written into the tree, as when a file and a directory share its name"; return 1; }; fi
  done
}
trailer() {
  git log -1 --format=%B "$1" | git stripspace > "$W/msg"
  git interpret-trailers --parse < "$W/msg" | grep -q . || echo >> "$W/msg"; echo "(cherry picked from commit $1)" >> "$W/msg"
}
carry() {
  local c x s ext; for c; do
    ext=; for x in $(paths "$c"); do held "$x" "$c" && ext=1; done
    for x in $(paths "$c"); do
      if unacc "$x" "$c"; then
        [ -n "$ext" ] && ! foreign "$x" && ! held "$x" "$c" && { echo "STOP $(git log -1 --format='%h %s' "$c") also changes $x, which $pr and its base do not hold, so it spans two pull requests and the split must change"; return 1; }
        apply_c "$c" ":(literal)$x" || return 1
      else
        s=$c; [ -n "$(git rev-list -1 --first-parent --no-merges "$PH" "^$c" -- ":(literal)$x")" ] || s=$PH
        put "$x" "$s" || { echo "STOP $x cannot be written into the tree, as when a file and a directory share its name"; return 1; }
      fi
    done
    { git diff --cached --quiet && { grep -q -x -F "$c" "$W/held" || [ -z "$(paths "$c")" ]; }; } || { trailer "$c" && git commit -q --allow-empty --no-verify -F "$W/msg" --author="$(git log -1 --format='%an <%ae>' "$c")" --date="$(git log -1 --format=%ad --date=raw "$c")"; } || return 1
  done
}
stale() {
  local t x b v c; for t; do b=$(git merge-base "$PH" "$t")
    for x in $(paths "${mine[@]}"); do shared "$x" && continue; v=$(ver "$t" "$x")
      { [ "$v" = "$(ver "$PH" "$x")" ] || [ "$v" = "$(ver "$b" "$x")" ]; } && continue
      for c in $(git rev-list --full-history "$PH" "^$b" -- ":(literal)$x"); do [ "$v" = "$(ver "$c" "$x")" ] && continue 2; done
      echo "STOP $x changed on $t after the phase last took it, so the phase must merge it first"; return 1
    done
  done
}
matches() { ids --no-walk "$1" | grep -q -x -F -f "$W/fp" || cut -d ' ' -f 2 "$W/named" | grep -q -x -F "$1"; }
entries() { list "${PUSHED:-}" | awk -v b="${1#origin/}=" 'index($0, b) == 1 { print substr($0, length(b) + 1) }'; }
pushed() { entries "$1" | tail -1; }
pin() { local p; p=$(pushed "$1"); [ -n "$p" ] && git cat-file -e "$p^{commit}" 2>/dev/null && echo "$p"; }
pins() { local p; for p in $(entries "$1"); do git cat-file -e "$p^{commit}" 2>/dev/null && echo "$p"; done; }
pushed_here() {
  local p; p=$(pushed "$1")
  [ -n "$p" ] || ! git rev-parse -q --verify "refs/remotes/origin/${1#origin/}" >/dev/null ||
    { echo "STOP ${1#origin/} is on origin but has no PUSHED entry, so its developer commits cannot be told apart"; return 1; }
  for p in $(entries "$1"); do git cat-file -e "$p^{commit}" 2>/dev/null ||
    { echo "STOP ${1#origin/} was recorded at $p, which is not here, so its developer commits cannot be told apart"; return 1; }; done
  p=$(pushed "$1"); [ -z "$p" ] || git merge-base --is-ancestor "$p" "$2" ||
    { echo "STOP ${1#origin/} is at $(git rev-parse --short "$2"), which does not descend from its recorded head $(git rev-parse --short "$p"), so the branch was rewritten and may hold a developer's edits"; return 1; }
}
devs() {
  local p h=$2 c b; p=$(pin "$1") || return 0; shift 2; git merge-base --is-ancestor "$p" "$h" || return 0
  for c in $(git rev-list --reverse --first-parent --no-merges "$h" "^$p" $(not "$@") --invert-grep --grep="$REGEN"); do matches "$c" || git rev-parse --short "$c"; done
  for c in $(git rev-list --merges "$h" "^$p" $(not "$@") --invert-grep --grep="$MARK"); do
    for b in $(not "$@"); do git merge-base --is-ancestor "$c^2" "${b#^}" && { hand_edited "$c" && git rev-parse --short "$c"; continue 2; }; done; git rev-parse --short "$c"
  done
}
edits() {
  local x; git diff --name-only "$1" "$2" -- . "${GEN[@]}" "${LINES[@]}" ':(exclude).foundry'
  for x in $(git diff --name-only "$1" "$2" -- "$LINES_IN"); do [ -z "$(only_lines "$1" "$2" ":(literal)$x" | grep -v -E '^-(<{7}|={7}|>{7})')" ] || echo "$x"; done
}
hand_edited() {
  local t x; t=$(git merge-tree --write-tree "$1^1" "$1^2" 2>/dev/null | head -1); [ -n "$t" ] || return 0
  for x in $(edits "$t" "$1"); do [ "$(ver "$1" "$x")" = "$(ver "$PH" "$x")" ] || return 0; done; return 1
}
outside() { [ "$(ref "$1")" = "$D" ] || mine_b "$1" || ref "$1"; }
holds_default_of() { local on=$1 t m; shift; for t; do for m in $(git merge-base --all "$t" "$D"); do git merge-base --is-ancestor "$m" "$on" || return 1; done; done; }
refresh() {
  local pr base extra merged wt head tips t new m new_c taken; IFS=: read -r pr base extra merged <<< "$3"; setup "$1" "$2"; shift 3; new_c=("$@")
  mine_b "$pr" || { echo "STOP $pr is not in OWN, so it is not one of this phase's pull request branches"; exit 1; }
  pushed_here "$pr" HEAD || exit 1
  for t in "$base" $(list "$extra") $(list "$merged"); do git rev-parse -q --verify "$(ref "$t")^{commit}" >/dev/null || { echo "STOP $t is not a branch here"; exit 1; }; done
  taken=$D; [ "$(ref "$base")" = "$D" ] || git merge-base --is-ancestor "$D" "$(ref "$base")" || { taken=
    [ -z "$merged" ] && holds_default_of "$(ref "$base")" "$PH" HEAD || { echo "STOP $base does not hold $D, so $pr must target it with $base merged in"; exit 1; }; }
  wt=$(pwd) head=$(git rev-parse HEAD) tips=$(for b in "$base" $(list "$extra"); do ref "$b"; done)
  [ ${#new_c[@]} = 0 ] || new_c=($(git rev-list --no-merges --no-walk=unsorted "${new_c[@]}"))
  mine=($(own "$head" "$D" "$base" $(list "$extra") $(list "$merged")) "${new_c[@]}")
  accounted HEAD $tips $(refs "$merged") $(pins "$pr"); cp "$W/acc" "$W/held"; [ ${#new_c[@]} = 0 ] || printf '%s\n' "${new_c[@]}" >> "$W/acc"
  stale $taken $(refs "$extra") $(outside "$base") || exit 1
  paths $(git rev-list --first-parent --no-merges "$PH" "^$D") > "$W/pp"
  for x in $(paths "${mine[@]}" | grep -v -x -F -f "$W/pp"); do
    dev=($(devs "$pr" "$head" "$D" "$base" $(list "$extra") $(list "$merged"))); [ ${#dev[@]} = 0 ] || { echo "DEVELOPER-COMMITS $pr $(printf '%s ' "${dev[@]}")"; exit 1; }
    echo "STOP $pr would carry $x, which the phase does not change"; exit 1; done
  [ ${#new_c[@]} = 0 ] || carry "${new_c[@]}" || { git reset -q --hard "$head"; echo "STOP the branch is back at $head"; exit 1; }
  mine=($(own HEAD "$D" "$base" $(list "$extra") $(list "$merged"))); accounted HEAD $tips $(refs "$merged") $(pins "$pr")
  at "$(ref "$base")" && merge_in $(echo "$tips" | sed 1d) && overlay "${mine[@]}" || { done_at "$wt"; git reset -q --hard "$head"; exit 1; }
  t=$(git write-tree); done_at "$wt"
  new=$(for x in $tips; do git merge-base --is-ancestor "$x" HEAD || echo "$x"; done)
  if [ -n "$new" ] || ! same "$t" HEAD; then
    m=$(git commit-tree "$t" -p HEAD $(for x in ${new:-$(echo "$tips" | head -1)}; do printf -- '-p\n%s\n' "$x"; done) -m "Merge $(echo $tips) into $pr" -m "(s-stack refresh)") && git merge -q --ff-only "$m" || exit 1
    echo "merged $m"
  else echo "up to date with $(echo $tips)"; fi
}
deps_of() { local s b e x m; for s in "${specs[@]}"; do IFS=: read -r b e x m <<< "$s"; [ "${b#origin/}" = "${1#origin/}" ] && { echo "${e#origin/}"; list "$x,$m" | sed 's,^origin/,,'; }; done; }
hd() { grep -q -x -F -- "${1#origin/}" "$W/landed" && git rev-parse -q --verify "refs/remotes/origin/${1#origin/}" >/dev/null && echo "origin/${1#origin/}" || echo "$1"; }
above() { local d; for d in $(deps_of "$1"); do { [ "$d" = "${2#origin/}" ] || above "$d" "$2"; } && return 0; done; return 1; }
prove() {
  local orch=$1 fail=0 top s c f l t x o i b v m p n h deps landed lp dev; setup "$2" "$3"; shift 3; specs=("$@") top=$(pwd)
  spec() {
    IFS=: read -r pr base extra merged <<< "$1"; n=${pr#origin/} lp=
    { echo "$landed" | grep -q -x -F -- "$n" || git merge-base --is-ancestor "$pr" "$D"; } && lp=1 && echo "$n" >> "$W/landed" && pr=$(hd "$pr")
    mine=($(own "$pr" "$D" "$base" $(list "$extra") $(list "$merged")))
  }
  deps=$(for s; do IFS=: read -r _ b x m <<< "$s"; ref "$b"; refs "$x"; refs "$m"; done)
  landed=$( { for s; do IFS=: read -r _ _ _ m <<< "$s"; list "$m"; done; list "${MERGED:-}"; } | sed 's,^origin/,,'); : > "$W/landed"
  git rev-list --first-parent "$orch" > "$W/ofp"
  paths $(git rev-list --first-parent --no-merges "$PH" "^$D") > "$W/pp"
  for m in $(git rev-list --first-parent --merges "$PH" "^$D" | grep -v -x -F -f "$W/ofp"); do
    for p in $(git rev-parse "$m^@" | sed 1d); do
      grep -q -x -F "$p" "$W/ofp" && continue
      for b in "$D" $deps; do git merge-base --is-ancestor "$p" "$b" && continue 2; done
      echo "FAIL $(git log -1 --format='%h %s' "$m") merges $(git rev-parse --short "$p"), whose commits are not phase commits: a delegate's branch merged into the phase"; fail=1
    done
    t=$(git merge-tree --write-tree "$m^1" "$m^2" 2>/dev/null | head -1)
    [ -n "$t" ] || { echo "FAIL $(git log -1 --format='%h %s' "$m") cannot be merged again to check it for edits"; fail=1; continue; }
    for x in $(edits "$t" "$m"); do
      grep -q -x -F -- "$x" "$W/pp" && ! foreign "$x" && continue
      echo "FAIL $(git log -1 --format='%h %s' "$m") edits $x inside the merge, so no pull request carries the edit"; fail=1
    done
  done
  for s; do
    spec "$s"; paths "${mine[@]}" > "$W/own.${n//\//_}"
    echo "$n:$(git diff --shortstat "$(ref "$base")...$pr" -- . "${GEN[@]}")"
    for c in ${mine[@]}; do ! git merge-base --is-ancestor "$c" "$orch" || { echo "FAIL $pr: $c is already on $orch, so its pull request is an undeclared dependency"; fail=1; }; done
    [ -n "$lp" ] || for x in $(grep -v -x -F -f "$W/pp" "$W/own.${n//\//_}"); do echo "FAIL $pr: it changes $x, which the phase does not"; fail=1; done
    for c in $(git rev-list --no-merges "$pr" $(not "$D" "$base" $(list "$extra") $(list "$merged")) --grep="$REGEN"); do
      for f in $(git diff-tree --no-commit-id --name-only -r "$c" -- . "${GEN[@]}" "${LINES[@]}"); do echo "FAIL $pr: regenerate commit $c changes $f"; fail=1; done
      l=$(only_lines "$c^" "$c"); [ -z "$l" ] || { echo "FAIL $pr: regenerate commit $c changes $l"; fail=1; }
    done
    for f in $(git diff --name-only "$D...$pr" -- .foundry); do echo "FAIL $pr: contains $f"; fail=1; done
    [ -n "$lp" ] && continue
    accounted "$pr" $(refs "$merged") $(pins "$n")
    h=$pr; git rev-parse -q --verify "refs/remotes/origin/$n" >/dev/null && h=origin/$n
    pushed_here "$n" "$h" || fail=1
    dev=($(devs "$n" "$h" "$D" "$base" $(list "$extra") $(list "$merged"))); [ ${#dev[@]} = 0 ] || { echo "DEVELOPER-COMMITS $pr $(printf '%s ' "${dev[@]}")"; fail=1; }
    at "$(git merge-base "$(ref "$base")" "$pr")"
    merge_in $(for e in $(list "$extra"); do git merge-base "$(ref "$e")" "$pr"; done) && overlay "${mine[@]}" && t=$(git write-tree) || t=
    done_at "$top"
    [ -n "$t" ] && same "$t" "$pr" || { [ -z "$t" ] || git diff --stat "$t" "$pr" -- . "${GEN[@]}" "${LINES[@]}"; echo "FAIL $pr: its head differs from its target tree"; fail=1; }
  done
  for x in $(cat "$W/pp"); do
    l=; [ "$(ver "$PH" "$x")" = "$(ver "$D" "$x")" ] && l=1
    o=(); for s; do IFS=: read -r pr _ <<< "$s"; n=${pr#origin/}; grep -q -x -F -- "$x" "$W/own.${n//\//_}" || continue
      [ -n "$l" ] || ! grep -q -x -F -- "$n" "$W/landed" || [ "$(ver "$(hd "$pr")" "$x")" = "$(ver "$PH" "$x")" ] && o+=("$pr"); done
    [ ${#o[@]} -gt 0 ] || [ -z "$l" ] || continue
    [ ${#o[@]} -gt 0 ] || { accounted $(for n in $(cat "$W/landed"); do hd "$n"; done)
      if unacc "$x"; then echo "FAIL $x has not landed and is in no open pull request, so it needs a new pull request"
      else echo "FAIL $x differs between the phase and $D and no open pull request holds it: if the phase changed it, open a pull request for its commits; if $D changed it, for example a developer commit on a merged pull request, merge $D into the phase"; fi; fail=1; continue; }
    t=${o[0]}; for i in "${o[@]}"; do above "$i" "$t" && t=$i; done
    for i in "${o[@]}"; do [ "$i" = "$t" ] || above "$t" "$i" || { echo "FAIL $x is in $i and $t, which are not in one stack"; fail=1; continue 2; }; done
    for s; do IFS=: read -r pr base _ merged <<< "$s"; [ "$pr" = "$t" ] && accounted "$(hd "$pr")" $(refs "$merged") $(pins "$pr") && b=$base; done
    if unacc "$x" && [ "$(ver "$(hd "$t")" "$x")" != "$(ver "$PH" "$x")" ]; then echo "FAIL $x: $t lacks phase commits $(git rev-list --first-parent --no-merges "$PH" "^$D" -- ":(literal)$x" | grep -v -x -F -f "$W/acc" | git log --stdin --no-walk=unsorted --format='%h %s' | tr '\n' ';'), so they need a pull request"; fail=1
    elif [ -n "$l" ] && ! grep -q -x -F -- "${t#origin/}" "$W/landed" && v=$(ver "$t" "$x") && [ "$v" != "$(ver "$PH" "$x")" ] && [ "$v" != "$(ver "$(ref "$b")" "$x")" ]; then echo "FAIL $x: $t holds a version that is neither the phase's nor $b's"; fail=1; fi
  done
  [ "$fail" = 0 ] || { echo "NOT EQUAL"; exit 1; }
  echo EQUAL
  for s; do IFS=: read -r pr _ <<< "$s"; n=${pr#origin/}
    if grep -s -q -x -F -- "$n" "$W/landed"; then entries "$n"
    else h=$(git rev-parse "$pr"); for p in $(entries "$n"); do git merge-base --is-ancestor "$p" "$h" || echo "$p"; done; echo "$h"; fi | sed "s|^|$n=|"
  done | paste -s -d , - | sed 's/^/RECORD /'
}
case ${1:-} in
  refresh | prove) "$@" ;;
  *) echo "usage: bash pr.sh refresh|prove ..."; exit 2 ;;
esac
```
