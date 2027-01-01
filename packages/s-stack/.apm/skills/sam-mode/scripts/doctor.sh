#!/usr/bin/env bash
# Run as launch.sh --doctor, whose usage text describes it. It must change
# nothing: no file, process, lock or worktree, and no temporary file.
# Kept to Bash 3.2 features, because that is what macOS ships at /bin/bash.
#
# Each check prints one record, "<ok|WARN|FAIL>\t<name>\t<detail>". The checks
# run at the same time, each in its own subshell, so one that crashes or hangs
# costs only its own line.
set -uo pipefail
export LC_ALL=C

checks='tmux workmux claude git gh gh_stack foundry disk worktrees cache'

# Seconds. budget bounds the whole run, and quick any command but du.
budget=${S_STACK_DOCTOR_SECONDS:-15}
quick=8

idle_days=14
cache_warn_gb=5
kb_per_gb=1048576

type -P perl >/dev/null 2>&1 || { printf 'doctor.sh: perl not found on PATH\n' >&2; exit 3; }

record() {
  printf '%s\t%s\t%s\n' "$1" "$2" "$3"
}

# Runs a command for at most <seconds> and never past the budget, then kills its
# whole process group and exits 124: a child left alive would hold the pipe the
# caller reads. macOS may have no timeout command, so perl does it.
bounded() {
  local limit=$1 left=$((budget - SECONDS))
  shift
  [ "$limit" -le "$left" ] || limit=$left
  [ "$limit" -ge 1 ] || return 124
  perl -e '
    my $limit = shift;
    defined(my $pid = fork) or exit 126;
    if (!$pid) { setpgrp; exec { $ARGV[0] } @ARGV; exit 127 }
    my $stop = sub { kill "KILL", -$pid; waitpid $pid, 0; exit 124 };
    $SIG{$_} = $stop for qw(ALRM INT TERM HUP);
    alarm $limit;
    waitpid $pid, 0;
    exit($? & 127 ? 128 + ($? & 127) : $? >> 8);
  ' "$limit" "$@" </dev/null 2>/dev/null
}

at_least() {
  awk -v have="$1" -v want="$2" 'BEGIN {
    split(have, h, "."); n = split(want, w, ".")
    for (i = 1; i <= n; i++) if (h[i] + 0 != w[i] + 0) exit !(h[i] + 0 > w[i] + 0)
  }'
}

check_on_path() {
  local path
  if path=$(type -P "$1"); then record ok "$1" "$path"; else record FAIL "$1" 'not found on PATH'; fi
}

# check_version <tool> <minimum> [<wanted> <what needs the wanted version>]
check_version() {
  local tool=$1 minimum=$2 wanted=${3:-} reason=${4:-} output version
  type -P "$tool" >/dev/null || { record FAIL "$tool" 'not found on PATH'; return; }
  output=$(bounded "$quick" "$tool" --version)
  if ! [[ $output =~ [0-9]+(\.[0-9]+)+ ]]; then
    record FAIL "$tool" "$tool --version gave no version"
    return
  fi
  version=${BASH_REMATCH[0]}
  if ! at_least "$version" "$minimum"; then
    record FAIL "$tool" "$version, needs $minimum or later"
  elif [ -n "$wanted" ] && ! at_least "$version" "$wanted"; then
    record WARN "$tool" "$version, $reason needs $wanted or later"
  else
    record ok "$tool" "$version"
  fi
}

check_tmux() { check_on_path tmux; }
check_workmux() { check_on_path workmux; }
check_gh() { check_on_path gh; }
check_claude() { check_version claude 2.1.224 2.1.330 "AFK mode's usage figures"; }
check_git() { check_version git 2.43; }

check_gh_stack() {
  # gh otherwise records its update checks and telemetry on disk.
  if GH_NO_UPDATE_NOTIFIER=1 GH_NO_EXTENSION_UPDATE_NOTIFIER=1 GH_TELEMETRY=false bounded "$quick" gh stack --version >/dev/null; then
    record ok 'gh stack' available
  else
    record FAIL 'gh stack' 'gh stack --version failed'
  fi
}

check_foundry() {
  local top ignored
  top=$(bounded "$quick" git rev-parse --show-toplevel) || { record FAIL .foundry 'not in a git worktree'; return; }
  ignored=$(bounded "$quick" git -C "$top" check-ignore .foundry/plans/doctor/README.md .foundry/feature-roadmaps/doctor/README.md)
  case $? in
    0) record FAIL .foundry "git ignores $(printf '%s\n' "$ignored" | sed 's|/doctor/README.md$|/|' | paste -sd ' ' -), which sam-mode tracks" ;;
    1) record ok .foundry 'not ignored' ;;
    *) record FAIL .foundry 'git check-ignore failed' ;;
  esac
}

check_disk() {
  local used free
  read -r used free <<EOF
$(bounded "$quick" df -Pk . | awk -v gb="$kb_per_gb" 'NR == 2 { for (i = 2; i <= NF; i++) if ($i ~ /^[0-9]+%$/) { printf "%d %d\n", $i, $(i - 1) / gb; exit } }')
EOF
  if [ -z "$used" ]; then
    record WARN disk 'df gave no usage'
  elif [ "$used" -ge 90 ]; then
    record FAIL disk "$used% used, $free GB free"
  elif [ "$used" -ge 80 ]; then
    record WARN disk "$used% used, $free GB free"
  else
    record ok disk "$used% used, $free GB free"
  fi
}

# Prints "<KB>\t<path>", with - for a size that did not arrive in the budget.
size_of() {
  local kb
  kb=$(bounded "$budget" du -sk "$1" | awk '{ print $1; exit }')
  printf '%s\t%s\n' "${kb:--}" "$1"
}

# Prints a worktree's size_of line when its HEAD last moved before <cutoff>, and
# "?\t<path>" when git could not say. git gc empties the reflog of a worktree
# left long enough, so the date of HEAD's commit stands in for it.
idle_worktree() {
  local path=$1 cutoff=$2 moved
  moved=$(bounded "$quick" git -C "$path" log -g -1 --date=unix --format=%gd HEAD | tr -cd '0-9')
  [ -n "$moved" ] || moved=$(bounded "$quick" git -C "$path" log -1 --format=%ct HEAD)
  if [ -z "$moved" ]; then
    printf '?\t%s\n' "$path"
  elif [ "$moved" -lt "$cutoff" ]; then
    size_of "$path"
  fi
}

check_worktrees() {
  local listed cutoff path
  listed=$(bounded "$quick" git worktree list --porcelain) || { record WARN worktrees 'git worktree list failed'; return; }
  cutoff=$(($(date +%s) - idle_days * 86400))
  # The first worktree listed is the main checkout.
  printf '%s\n' "$listed" | awk '/^worktree / && n++ { print substr($0, 10) }' | while IFS= read -r path; do
    [ ! -d "$path" ] || idle_worktree "$path" "$cutoff" &
  done | sort -rn | awk -F '\t' -v gb="$kb_per_gb" -v days="$idle_days" '
    { name = $2; sub(/.*\//, "", name) }
    $1 == "?" { unread = unread (unread ? ", " : "") name; next }
    { idle++ }
    $1 == "-" { unknown = unknown (unknown ? ", " : "") name; next }
    { measured = measured (measured ? ", " : "") sprintf("%s (%.1f GB)", name, $1 / gb) }
    END {
      detail = idle ? idle " idle for " days " days: " : "none idle for " days " days"
      detail = detail measured (measured && unknown ? "; " : "") (unknown ? "size unknown: " unknown : "")
      if (unread) detail = detail "; git could not read: " unread
      printf "%s\tworktrees\t%s\n", (idle || unread != "" ? "WARN" : "ok"), detail
    }'
}

check_cache() {
  local root=$HOME/.cache/s-stack path
  [ -d "$root" ] || { record ok cache "no $root"; return; }
  shopt -s nullglob dotglob
  for path in "$root"/*; do
    size_of "$path" &
  done | sort -rn | awk -F '\t' -v gb="$kb_per_gb" -v limit="$cache_warn_gb" -v root="$root" '
    { name = $2; sub(/.*\//, "", name) }
    $1 == "-" { unknown = unknown (unknown ? ", " : "") name; next }
    { total += $1; if (++known <= 3) largest = largest (largest ? ", " : "") sprintf("%s (%.1f GB)", name, $1 / gb) }
    END {
      detail = sprintf("%s%.1f GB in %s", unknown ? "at least " : "", total / gb, root)
      if (known) detail = detail ", largest " largest
      if (unknown) detail = detail "; size unknown: " unknown
      printf "%s\tcache\t%s\n", (unknown != "" || total > limit * gb ? "WARN" : "ok"), detail
    }'
}

# Prints "<position>\t<record>", so the lines can be put back in order.
run_check() {
  local position=$1 name=$2 result
  result=$("check_$name" 2>/dev/null)
  [ -n "$result" ] || result=$(record FAIL "$name" 'the check crashed')
  printf '%s\t%s\n' "$position" "$result"
}

position=0
for check in $checks; do
  position=$((position + 1))
  run_check "$position" "$check" &
done | sort -n | awk -F '\t' '
  { printf "%-4s  %-9s  %s\n", $2, $3, $4 }
  $2 == "FAIL" { failed = 1 }
  END { exit failed }'
