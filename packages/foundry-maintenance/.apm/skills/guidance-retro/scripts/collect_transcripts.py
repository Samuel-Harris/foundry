#!/usr/bin/env python3
"""Digest local Claude Code and Cursor agent transcripts for guidance-retro miners.

Reads every top-level session modified inside the window, keeps what a miner needs
(human messages, including those sent while the agent worked, interruptions,
rejected tool calls, answers to questions, assistant prose, which tools ran, which
skills were loaded, which models answered) and drops other tool output. Writes:

    OUT/sessions/<host>-<id>.md   one digest per session, holding its turns inside the
                                  window. A digest over --slice-chars continues in
                                  <host>-<id>.part2.md and so on.
    OUT/timeline/<day>.md         everything the person did that day (UTC), across
                                  sessions and in time order, each with the end of
                                  the agent message before it. Cursor records no
                                  times, so its sessions are absent.
    OUT/summary.json              counts, plus `slices` and `timeline_slices`, which
                                  group those files into batches of about
                                  --slice-chars characters, one per miner subagent.
                                  `signals` counts what the person did, for
                                  comparing one window with another.

--started-in-window drops sessions that began before the window, so a trial is
judged only on sessions that loaded the trial's guidance.

--project limits the run to sessions started in that checkout or any directory
whose path continues it, which covers sibling worktree folders such as
`<checkout>__worktrees/` or `<checkout>.worktrees/` and nested ones such as
`<checkout>/.claude/worktrees/`. Hosts name a session's folder after its path
with punctuation replaced by hyphens, so a different checkout whose path merely
continues this one (`<checkout>-old`) matches too: check `projects` in the
summary.

Usage:
    collect_transcripts.py --since 2026-10-21 --out RUN/transcripts [--project ~/code/app ...]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Literal

from digest import Window, add_window_args, pack_slices, print_summary, truncate, write_summary

Host = Literal["claude-code", "cursor"]

USER_LIMIT = 3000
ASSISTANT_LIMIT = 1200
TIMELINE_MESSAGE_LIMIT = 600
TIMELINE_CONTEXT_CHARS = 240
SKILL_PATH = re.compile(r"skills/([a-z0-9][a-z0-9-]*)/SKILL\.md")
COMMAND_NAME = re.compile(r"<command-name>/?([^<\s]+)</command-name>")
CURSOR_QUERY = re.compile(r"<user_query>(.*?)</user_query>", re.DOTALL)
CURSOR_ATTACHED_SKILL = re.compile(r"^Skill Name: (\S+)", re.MULTILINE)
# Claude Code writes these as `user` records, but nobody typed them. Older records carry no `origin`.
PUNCTUATION_RUN = re.compile(r"[^A-Za-z0-9]+")
INTERRUPTION = "[Request interrupted by user"
REJECTIONS = ("user-rejected", "cancelled")
REJECTION_REPLY = re.compile(r"the user said:\n(.*)", re.DOTALL)
QUESTION_ANSWERS = ("Your questions have been answered:", "User has answered your questions:")
MACHINE_TEXT = ("<task-notification>", "<local-command-stdout>", "<local-command-caveat>", "<bash-stdout>")


TYPED = "user"
QUEUED = "user, while the agent worked"
INTERRUPTED = "user interrupted"
REJECTED = "user rejected a tool call"
ANSWERED = "user answered"
PERSON_ROLES = (TYPED, QUEUED, INTERRUPTED, REJECTED, ANSWERED)


@dataclass(frozen=True)
class Turn:
    role: str
    text: str
    at: datetime | None = None
    ending: str = ""


@dataclass
class Session:
    host: Host
    id: str
    project: str
    path: Path
    modified: datetime
    started: datetime | None = None
    turns: list[Turn] = field(default_factory=list)
    skills: set[str] = field(default_factory=set)
    models: Counter[str] = field(default_factory=Counter)
    subagents: int = 0
    unreadable_lines: int = 0

    def say(self, role: str, text: str, limit: int, at: datetime | None = None) -> None:
        if text.strip():
            self.turns.append(Turn(role, truncate(text, limit), at, " ".join(text.split())[-TIMELINE_CONTEXT_CHARS:]))

    def tool(self, name: str, tool_input: object, at: datetime | None = None) -> None:
        self.skills.update(SKILL_PATH.findall(json.dumps(tool_input)))
        if self.turns and self.turns[-1].role == "tools":
            self.turns[-1] = Turn("tools", f"{self.turns[-1].text}, {name}", self.turns[-1].at)
        else:
            self.turns.append(Turn("tools", name, at))

    @property
    def human_turns(self) -> int:
        return sum(1 for turn in self.turns if turn.role in (TYPED, QUEUED))

    def keep_window(self, window: Window) -> None:
        self.turns = [turn for turn in self.turns if turn.at is None or window.contains(turn.at)]

    def render(self, limit: int) -> list[str]:
        """The digest as one page, or as several of about `limit` characters that each repeat the header."""
        header = "\n".join([
            f"# {self.host} session {self.id}",
            "",
            f"- project: {self.project}",
            f"- started: {f'{self.started:%Y-%m-%d %H:%M} UTC' if self.started else 'not recorded'}",
            f"- modified: {self.modified:%Y-%m-%d %H:%M} UTC",
            f"- skills loaded: {', '.join(sorted(self.skills)) or 'none seen'}",
            f"- models: {', '.join(sorted(self.models)) or 'not recorded'}",
            f"- subagent transcripts: {self.subagents}",
            "",
        ])
        pages: list[list[str]] = [[header]]
        size = len(header)
        for turn in self.turns:
            stamp = f"[{turn.at:%m-%d %H:%M}] " if turn.at else ""
            line = f"[tools: {turn.text}]\n" if turn.role == "tools" else f"{stamp}**{turn.role}:** {turn.text}\n"
            if size + len(line) > limit and len(pages[-1]) > 1:
                pages.append([header])
                size = len(header)
            pages[-1].append(line)
            size += len(line)
        return ["\n".join(page) for page in pages]


def read_lines(session: Session) -> Iterator[dict[str, Any]]:
    with session.path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                session.unreadable_lines += 1
                continue
            if isinstance(record, dict):
                yield record


def text_blocks(content: object) -> list[str]:
    if isinstance(content, str):
        return [content]
    if not isinstance(content, list):
        return []
    return [block.get("text", "") for block in content if isinstance(block, dict) and block.get("type") == "text"]


def tool_blocks(content: object) -> list[dict[str, Any]]:
    if not isinstance(content, list):
        return []
    return [block for block in content if isinstance(block, dict) and block.get("type") == "tool_use"]


def typed_by_person(record: dict[str, Any]) -> bool:
    origin = (record.get("origin") or {}).get("kind")
    return not record.get("isCompactSummary") and origin in (None, "human")


def timestamp(record: dict[str, Any]) -> datetime | None:
    value = record.get("timestamp")
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def read_queued(session: Session, record: dict[str, Any], at: datetime | None) -> None:
    attachment = record.get("attachment")
    if not isinstance(attachment, dict) or attachment.get("type") != "queued_command":
        return
    if (attachment.get("origin") or {}).get("kind") != "human":
        return
    for text in text_blocks(attachment.get("prompt")):
        session.say(QUEUED, text, USER_LIMIT, at)


def read_responses(session: Session, record: dict[str, Any], content: object, at: datetime | None) -> None:
    """Record a rejected tool call and the answers to a question, which hosts store as tool results."""
    for block in content if isinstance(content, list) else []:
        if not isinstance(block, dict) or block.get("type") != "tool_result":
            continue
        result = "\n".join(text_blocks(block.get("content")))
        if record.get("toolDenialKind") in REJECTIONS:
            reply = REJECTION_REPLY.search(result)
            session.say(REJECTED, reply.group(1) if reply else "(no reason given)", USER_LIMIT, at)
        elif result.startswith(QUESTION_ANSWERS):
            session.say(ANSWERED, result.split(":", 1)[1], USER_LIMIT, at)


def parse_claude(session: Session) -> None:
    for record in read_lines(session):
        at = timestamp(record)
        session.started = session.started or at
        read_queued(session, record, at)
        message = record.get("message")
        if not isinstance(message, dict) or record.get("isMeta"):
            continue
        content = message.get("content")
        if record.get("type") == "user":
            if not typed_by_person(record):
                continue
            read_responses(session, record, content, at)
            for text in text_blocks(content):
                session.skills.update(COMMAND_NAME.findall(text))
                if text.startswith(INTERRUPTION):
                    # Claude Code follows a rejected tool call with an interruption record for the same act.
                    if session.turns and session.turns[-1].role == REJECTED:
                        continue
                    session.say(INTERRUPTED, text.strip("[]"), USER_LIMIT, at)
                elif not text.lstrip().startswith(MACHINE_TEXT):
                    session.say(TYPED, text, USER_LIMIT, at)
        elif record.get("type") == "assistant":
            model = message.get("model")
            if model and not model.startswith("<"):
                session.models[model] += 1
            for text in text_blocks(content):
                session.say("assistant", text, ASSISTANT_LIMIT, at)
            for block in tool_blocks(content):
                tool_input = block.get("input") or {}
                if block.get("name") == "Skill" and isinstance(tool_input, dict) and tool_input.get("skill"):
                    session.skills.add(str(tool_input["skill"]))
                session.tool(str(block.get("name")), tool_input, at)


def parse_cursor(session: Session) -> None:
    for record in read_lines(session):
        message = record.get("message")
        if not isinstance(message, dict):
            continue
        content = message.get("content")
        if record.get("role") == "user":
            for text in text_blocks(content):
                session.skills.update(CURSOR_ATTACHED_SKILL.findall(text))
                query = CURSOR_QUERY.search(text)
                session.say(TYPED, query.group(1) if query else text, USER_LIMIT)
        elif record.get("role") == "assistant":
            for text in text_blocks(content):
                session.say("assistant", text, ASSISTANT_LIMIT)
            for block in tool_blocks(content):
                session.tool(str(block.get("name")), block.get("input") or {})


def modified_at(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)


def folder_key(path_or_folder: str) -> str:
    """The form both hosts' project folder names reduce to: punctuation runs as one hyphen, no edge hyphens."""
    return PUNCTUATION_RUN.sub("-", path_or_folder).strip("-")


def in_projects(folder: str, projects: tuple[Path, ...]) -> bool:
    if not projects:
        return True
    key = folder_key(folder)
    return any(key == prefix or key.startswith(f"{prefix}-") for prefix in (folder_key(str(project)) for project in projects))


def discover(claude_root: Path, cursor_root: Path, window: Window, projects: tuple[Path, ...]) -> list[Session]:
    sessions: list[Session] = []
    for path in sorted(claude_root.glob("*/*.jsonl")):
        modified = modified_at(path)
        if window.contains(modified) and in_projects(path.parent.name, projects):
            session = Session("claude-code", path.stem, path.parent.name, path, modified)
            session.subagents = len(list((path.with_suffix("") / "subagents").glob("*.jsonl")))
            sessions.append(session)
    for path in sorted(cursor_root.glob("*/agent-transcripts/*/*.jsonl")):
        modified = modified_at(path)
        if path.stem == path.parent.name and window.contains(modified) and in_projects(path.parents[2].name, projects):
            session = Session("cursor", path.stem, path.parents[2].name, path, modified)
            session.subagents = len(list((path.parent / "subagents").glob("*.jsonl")))
            sessions.append(session)
    return sessions


def timeline_entries(session: Session) -> Iterator[tuple[datetime, str]]:
    said_before = ""
    for turn in session.turns:
        if turn.role == "assistant":
            said_before = turn.ending
        elif turn.role in PERSON_ROLES and turn.at:
            yield turn.at, "\n".join([
                f"## {turn.at:%H:%M} {turn.role}",
                "",
                f"- session: {session.id} in {session.project}",
                f"- agent before: {said_before or '(nothing yet)'}",
                "",
                truncate(turn.text, TIMELINE_MESSAGE_LIMIT),
                "",
            ])


def write_timeline(out: Path, entries: list[tuple[datetime, str]]) -> list[tuple[str, int]]:
    days: dict[str, list[str]] = {}
    for at, text in sorted(entries):
        days.setdefault(f"{at:%Y-%m-%d}", []).append(text)
    (out / "timeline").mkdir(exist_ok=True)
    written = []
    for day, texts in days.items():
        page = "\n".join([f"# {day} (UTC)", "", *texts])
        (out / "timeline" / f"{day}.md").write_text(page, encoding="utf-8")
        written.append((f"timeline/{day}.md", len(page)))
    return written


def collect(
    claude_root: Path,
    cursor_root: Path,
    window: Window,
    out: Path,
    slice_chars: int,
    projects: tuple[Path, ...],
    started_in_window: bool = False,
) -> dict[str, Any]:
    sessions_dir = out / "sessions"
    sessions_dir.mkdir(parents=True, exist_ok=True)
    digests: list[tuple[str, int]] = []
    by_host: Counter[str] = Counter()
    models: Counter[str] = Counter()
    folders: set[str] = set()
    signals: Counter[str] = Counter({role: 0 for role in PERSON_ROLES})
    timeline: list[tuple[datetime, str]] = []
    unreadable = 0
    sessions = 0
    for session in discover(claude_root, cursor_root, window, projects):
        (parse_claude if session.host == "claude-code" else parse_cursor)(session)
        unreadable += session.unreadable_lines
        session.keep_window(window)
        if session.human_turns == 0:
            continue
        if started_in_window and not (session.started and window.contains(session.started)):
            continue
        for number, text in enumerate(session.render(slice_chars), start=1):
            suffix = f".part{number}" if number > 1 else ""
            relative = f"sessions/{session.host}-{session.id}{suffix}.md"
            (out / relative).write_text(text + "\n", encoding="utf-8")
            digests.append((relative, len(text)))
        sessions += 1
        by_host[session.host] += 1
        folders.add(session.project)
        models.update({model: 1 for model in session.models})
        signals.update(turn.role for turn in session.turns if turn.role in PERSON_ROLES)
        timeline.extend(timeline_entries(session))
    summary = {
        "window": window.to_dict(),
        "sessions": sessions,
        "by_host": dict(by_host),
        "sessions_per_model": dict(models.most_common()),
        "signals": dict(signals),
        "projects": sorted(folders),
        "unreadable_lines": unreadable,
        "slices": pack_slices(digests, slice_chars),
        "timeline_slices": pack_slices(write_timeline(out, timeline), slice_chars),
    }
    write_summary(out, summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_window_args(parser)
    parser.add_argument("--claude-root", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--cursor-root", type=Path, default=Path.home() / ".cursor" / "projects")
    parser.add_argument("--project", dest="projects", action="append", type=lambda value: Path(value).expanduser().resolve(), default=[], help="a checkout whose sessions, and its worktrees', to read; repeat for more (default: every project)")
    parser.add_argument("--started-in-window", action="store_true", help="drop sessions that began before --since")
    args = parser.parse_args(argv)
    window = Window.parse(args.since, args.until)
    summary = collect(args.claude_root, args.cursor_root, window, args.out, args.slice_chars, tuple(args.projects), args.started_in_window)
    print_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
