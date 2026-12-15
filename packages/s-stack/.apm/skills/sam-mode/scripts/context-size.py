#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_THRESHOLD = 300000


def fail(message: str) -> None:
    print(f"context-size.py: {message}", file=sys.stderr)
    sys.exit(2)


def session_id_from_marker(worktree: str, name: str) -> str:
    git_path = subprocess.run(
        ["git", "-C", worktree, "rev-parse", "--git-path", "s-stack-sessions"], capture_output=True, text=True
    )
    if git_path.returncode != 0:
        fail(f"git -C {worktree} rev-parse failed")
    markers = Path(git_path.stdout.strip())
    marker = (markers if markers.is_absolute() else Path(worktree) / markers) / name
    try:
        return marker.read_text().splitlines()[0].strip()
    except (OSError, IndexError):
        fail(f"no session marker at {marker}")


def find_transcript(session_id: str) -> Path:
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    found = sorted((config / "projects").glob(f"*/{session_id}.jsonl"))
    if not found:
        fail(f"no transcript for session {session_id} under {config / 'projects'}")
    return found[0]


def latest_context_size(transcript: Path) -> int:
    usage_by_id = {}
    with transcript.open(errors="replace") as lines:
        for line in lines:
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            message = entry.get("message")
            if entry.get("type") != "assistant" or entry.get("isSidechain") or not isinstance(message, dict):
                continue
            usage = message.get("usage")
            if message.get("model") == "<synthetic>" or not isinstance(usage, dict):
                continue
            usage_by_id[message.get("id") or entry.get("uuid")] = usage
    if not usage_by_id:
        fail(f"no assistant message with usage in {transcript}")
    usage = usage_by_id[list(usage_by_id)[-1]]
    return sum(int(usage.get(key) or 0) for key in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Print the context size of a session's latest request, then 'over' or 'ok' against the threshold."
    )
    parser.add_argument("--session-id", help="the session to read; default $CLAUDE_CODE_SESSION_ID")
    parser.add_argument("--worktree", help="read another session's id from its launcher marker in this worktree")
    parser.add_argument("--name", help="the session name for --worktree, such as <feature>-phase-<phase>")
    parser.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD, help=f"default {DEFAULT_THRESHOLD}")
    args = parser.parse_args()

    if args.worktree or args.name:
        if not (args.worktree and args.name) or args.session_id:
            fail("--worktree and --name go together and exclude --session-id")
        session_id = session_id_from_marker(args.worktree, args.name)
    else:
        session_id = args.session_id or os.environ.get("CLAUDE_CODE_SESSION_ID")
        if not session_id:
            fail("no session id: pass --session-id or run inside a Claude Code session")

    size = latest_context_size(find_transcript(session_id))
    print(f"{size} {'over' if size > args.threshold else 'ok'}")


if __name__ == "__main__":
    main()
