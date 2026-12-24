#!/usr/bin/env python3
import argparse
import json
import os
import sys
from pathlib import Path

DEFAULT_THRESHOLD = 300000


def fail(message: str) -> None:
    print(f"context-size.py: {message}", file=sys.stderr)
    sys.exit(2)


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
    parser.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD, help=f"default {DEFAULT_THRESHOLD}")
    args = parser.parse_args()

    session_id = args.session_id or os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not session_id:
        fail("no session id: pass --session-id or run inside a Claude Code session")

    size = latest_context_size(find_transcript(session_id))
    print(f"{size} {'over' if size > args.threshold else 'ok'}")


if __name__ == "__main__":
    main()
