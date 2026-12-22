#!/usr/bin/env python3
"""Render a guidance-retro run as an HTML page or a Cursor canvas.

Run from the root of the Foundry checkout the candidates name paths in. Reads
RUN/transcripts/summary.json, RUN/reviews/summary.json, RUN/routed/summary.json,
every RUN/candidates/*.json (each a JSON list of candidates) and, once it exists,
RUN/decisions.json (a JSON list of decisions), and writes the page to stdout.

A candidate's id is its file's stem and index, such as `review[3]`. One named by a
decision is shown under that decision, whatever its evidence. The rest are placed
by the evidence bar and grouped by package and file.

    build_report.py RUN --format html   > RUN/report.html
    build_report.py RUN --format canvas > RUN/report.canvas.tsx
    build_report.py RUN --format json   > RUN/report.json   (the page's data with every quote)

The two pages refuse to render while `unplaced` in the JSON is not empty: it lists
the candidates that no decision names although they change what the developer would
notice, and either clear the bar or come from candidates/workflow.json, whose
proposals the developer always discusses.

Evidence bar:
    add                    3 distinct sources (sessions plus PRs), else watching
    update, delete         one static item or 3 distinct sources, else watching
    delete, judgement      trusted, labelled as judgement
    delete, silence        always listed under "possibly obsolete"
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from guidance import require_foundry

TEMPLATES = Path(__file__).resolve().parent.parent / "references"
TEMPLATE_FILES = {"html": "report.html", "canvas": "report.canvas.tsx"}
REPORT_TOKEN = "__REPORT_JSON__"
TITLE_TOKEN = "__TITLE__"
MIN_SOURCES = 3
PAGE_QUOTES = 3
WORKFLOW_IDS = "workflow["
HOST_PREFIX = re.compile(r"^(claude-code|cursor)-")
PART_SUFFIX = re.compile(r"\.part\d+$")
PR_REF = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#\d+")

ACTIONS = ("add", "update", "delete")
BASES = ("evidence", "judgement", "silence")
EVIDENCE_SOURCES = ("transcript", "review", "static")
VERDICTS = ("agreed", "changed", "declined")


class Invalid(SystemExit):
    def __init__(self, field: str, problem: str) -> None:
        super().__init__(f"{field}: {problem}")


def text(raw: dict[str, Any], key: str, field: str, optional: bool = False) -> str | None:
    value = raw.get(key)
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value.strip():
        raise Invalid(f"{field}.{key}", "expected a non-empty string")
    return value


def choice(raw: dict[str, Any], key: str, allowed: tuple[str, ...], field: str) -> str:
    value = raw.get(key)
    if value not in allowed:
        raise Invalid(f"{field}.{key}", f"expected one of {', '.join(allowed)}, got {value!r}")
    return value


def flag(raw: dict[str, Any], key: str, field: str) -> bool:
    value = raw.get(key)
    if not isinstance(value, bool):
        raise Invalid(f"{field}.{key}", f"expected true or false, got {value!r}")
    return value


def reference(raw: dict[str, Any], field: str) -> str:
    """A session id, a PR ref or number (string or integer) or, for static evidence, a file path."""
    value = raw.get("ref")
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    return text(raw, "ref", field)


def https_url(value: str | None) -> str | None:
    """Keep only https links: the page turns them into clickable hrefs."""
    return value if value and value.startswith("https://") else None


@dataclass(frozen=True)
class Evidence:
    source: str
    ref: str
    url: str | None
    quote: str

    @classmethod
    def parse(cls, raw: Any, field: str) -> Evidence:
        if not isinstance(raw, dict):
            raise Invalid(field, "expected an object")
        return cls(
            source=choice(raw, "source", EVIDENCE_SOURCES, field),
            ref=reference(raw, field),
            url=https_url(text(raw, "url", field, optional=True)),
            quote=text(raw, "quote", field),
        )


@dataclass(frozen=True)
class Candidate:
    title: str
    action: str
    basis: str
    path: str
    package: str
    section: str | None
    change: str
    rationale: str
    visible: str | None
    evidence: tuple[Evidence, ...]

    @classmethod
    def parse(cls, raw: Any, field: str, root: Path) -> Candidate:
        if not isinstance(raw, dict):
            raise Invalid(field, "expected an object")
        action = choice(raw, "action", ACTIONS, field)
        basis = choice(raw, "basis", BASES, field)
        if action != "delete" and basis != "evidence":
            raise Invalid(f"{field}.basis", f"an {action} must rest on evidence, got {basis!r}")
        path = text(raw, "path", field)
        parts = Path(path).parts
        if len(parts) < 3 or parts[0] != "packages" or ".." in parts or not (root / "packages" / parts[1]).is_dir():
            raise Invalid(f"{field}.path", f"{path!r} is not inside an existing packages/<name>/ directory")
        if action != "add" and not (root / path).exists():
            raise Invalid(f"{field}.path", f"{path!r} does not exist, so it cannot be updated or deleted")
        if "visible" not in raw:
            raise Invalid(f"{field}.visible", "missing; say what the developer would notice, or null")
        evidence = raw.get("evidence", [])
        if not isinstance(evidence, list):
            raise Invalid(f"{field}.evidence", "expected a list")
        return cls(
            title=text(raw, "title", field),
            action=action,
            basis=basis,
            path=path,
            package=parts[1],
            section=text(raw, "section", field, optional=True),
            change=text(raw, "change", field),
            rationale=text(raw, "rationale", field),
            visible=text(raw, "visible", field, optional=True),
            evidence=tuple(Evidence.parse(item, f"{field}.evidence[{index}]") for index, item in enumerate(evidence)),
        )

    @property
    def distinct_sources(self) -> int:
        return len({(item.source, item.ref) for item in self.evidence if item.source != "static"})

    @property
    def has_static(self) -> bool:
        return any(item.source == "static" for item in self.evidence)


@dataclass(frozen=True)
class Answer:
    verdict: str
    note: str | None

    @classmethod
    def parse(cls, raw: Any, field: str) -> Answer | None:
        if raw is None:
            return None
        if not isinstance(raw, dict):
            raise Invalid(field, "expected an object or null")
        return cls(verdict=choice(raw, "verdict", VERDICTS, field), note=text(raw, "note", field, optional=True))


@dataclass(frozen=True)
class Decision:
    """One question for the developer, covering every candidate it would settle."""

    title: str
    today: str
    proposed: str
    recommendation: str
    major: bool
    trial: bool
    members: tuple[str, ...]
    answer: Answer | None

    @classmethod
    def parse(cls, raw: Any, field: str) -> Decision:
        if not isinstance(raw, dict):
            raise Invalid(field, "expected an object")
        members = raw.get("members")
        if not isinstance(members, list) or not members or not all(isinstance(member, str) for member in members):
            raise Invalid(f"{field}.members", "expected a non-empty list of candidate ids")
        return cls(
            title=text(raw, "title", field),
            today=text(raw, "today", field),
            proposed=text(raw, "proposed", field),
            recommendation=text(raw, "recommendation", field),
            major=flag(raw, "major", field),
            trial=flag(raw, "trial", field),
            members=tuple(members),
            answer=Answer.parse(raw.get("answer"), f"{field}.answer"),
        )


@dataclass(frozen=True)
class Digests:
    """The sessions and PRs the collectors wrote, so evidence can cite only what was read."""

    sessions: frozenset[str]
    prs: frozenset[str]

    @classmethod
    def read(cls, run: Path) -> Digests:
        return cls(
            sessions=frozenset(PART_SUFFIX.sub("", HOST_PREFIX.sub("", path.stem)) for path in (run / "transcripts" / "sessions").glob("*.md")),
            prs=frozenset(f"{path.parent.parent.name}/{path.parent.name}#{path.stem}" for path in (run / "reviews" / "prs").glob("*/*/*.md")),
        )

    def canonical(self, item: Evidence) -> Evidence | None:
        """Return the evidence with its ref in canonical form, or None when it cites nothing that was read."""
        if item.source == "static":
            return item
        if item.source == "review":
            ref = item.ref.strip()
            if PR_REF.fullmatch(ref):
                return replace(item, ref=ref) if ref in self.prs else None
            number = re.sub(r"\D", "", ref)
            matches = [pr for pr in self.prs if number and pr.endswith(f"#{number}")]
            return replace(item, ref=matches[0]) if len(matches) == 1 else None
        if item.ref in self.sessions:
            return item
        matches = [session for session in self.sessions if len(item.ref) >= 8 and session.startswith(item.ref)]
        return replace(item, ref=matches[0]) if len(matches) == 1 else None


def placement(candidate: Candidate) -> tuple[str, str | None]:
    """Return the report section a candidate belongs in, and why it fell short of the bar if it did."""
    if candidate.basis == "silence":
        return "obsolete", None
    if candidate.basis == "judgement":
        return "trusted", None
    if candidate.action != "add" and candidate.has_static:
        return "trusted", None
    if candidate.distinct_sources >= MIN_SOURCES:
        return "trusted", None
    return "watching", f"{candidate.distinct_sources} of {MIN_SOURCES} distinct sources"


def group(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    packages: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for entry in entries:
        packages.setdefault(entry["package"], {}).setdefault(entry["path"], []).append(entry)
    groups = []
    for package in sorted(packages):
        files = [
            {"path": path, "items": sorted(items, key=lambda item: (-item["sources"], item["title"]))}
            for path, items in sorted(packages[package].items())
        ]
        groups.append({"package": package, "files": files})
    return groups


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise SystemExit(f"{path}: missing; run the step that writes it first") from error
    except json.JSONDecodeError as error:
        raise SystemExit(f"{path}: invalid JSON: {error}") from error


def read_decisions(run: Path, known: set[str]) -> list[Decision]:
    path = run / "decisions.json"
    if not path.exists():
        return []
    raw = read_json(path)
    if not isinstance(raw, list):
        raise Invalid(path.name, "expected a JSON list of decisions")
    decisions = [Decision.parse(item, f"{path.name}[{index}]") for index, item in enumerate(raw)]
    seen: set[str] = set()
    for index, decision in enumerate(decisions):
        for member in decision.members:
            if member not in known:
                raise Invalid(f"{path.name}[{index}].members", f"no candidate has the id {member!r}")
            if member in seen:
                raise Invalid(f"{path.name}[{index}].members", f"{member!r} is already in a decision")
            seen.add(member)
    return decisions


def foundry_commit(root: Path) -> str:
    result = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True, check=False)
    return result.stdout.strip() or "unknown"


def coverage_notes(transcripts: dict[str, Any], reviews: dict[str, Any], routed: dict[str, Any], unmatched: int) -> list[str]:
    notes = []
    if unmatched:
        notes.append(f"{unmatched} evidence items cited a session or PR no collector read, and were dropped.")
    if reviews["truncated_pull_requests"]:
        notes.append(f"Comments on {', '.join(reviews['truncated_pull_requests'])} were cut at GitHub's per-page limit.")
    if transcripts["unreadable_lines"]:
        notes.append(f"{transcripts['unreadable_lines']} transcript lines could not be parsed and were skipped.")
    if routed["rejected"]:
        notes.append(f"{len(routed['rejected'])} miner observations were malformed and dropped.")
    if routed["missing_slices"]:
        notes.append(f"No miner output for slices {', '.join(routed['missing_slices'])}, so their digests are not in this report.")
    if routed["unknown_guidance"]:
        notes.append(f"Miners named guidance Foundry does not have: {', '.join(routed['unknown_guidance'])}.")
    return notes


def decision_entry(decision: Decision, candidates: dict[str, Candidate]) -> dict[str, Any]:
    members = [candidates[member] for member in decision.members]
    evidence = [item for candidate in members for item in candidate.evidence]
    return {
        **asdict(decision),
        "members": [
            {"id": member, "title": item.title, "action": item.action, "path": item.path, "change": item.change}
            for member, item in zip(decision.members, members)
        ],
        "sources": len({(item.source, item.ref) for item in evidence if item.source != "static"}),
        "evidence": [asdict(item) for item in evidence],
    }


def page_data(value: Any) -> Any:
    """Cut every evidence list to the quotes a page shows, keeping the source counts."""
    if isinstance(value, dict):
        return {key: page_data(item[:PAGE_QUOTES] if key == "evidence" else item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [page_data(item) for item in value]
    return value


def build_report(run: Path, root: Path) -> dict[str, Any]:
    transcripts = read_json(run / "transcripts" / "summary.json")
    reviews = read_json(run / "reviews" / "summary.json")
    routed = read_json(run / "routed" / "summary.json")
    sections: dict[str, list[dict[str, Any]]] = {"trusted": [], "obsolete": [], "watching": []}
    candidates: dict[str, Candidate] = {}
    digests = Digests.read(run)
    unmatched = 0
    for path in sorted((run / "candidates").glob("*.json")):
        raw = read_json(path)
        if not isinstance(raw, list):
            raise Invalid(path.name, "expected a JSON list of candidates")
        for index, item in enumerate(raw):
            candidate = Candidate.parse(item, f"{path.name}[{index}]", root)
            cited = [digests.canonical(evidence) for evidence in candidate.evidence]
            unmatched += cited.count(None)
            candidates[f"{path.stem}[{index}]"] = replace(candidate, evidence=tuple(evidence for evidence in cited if evidence))

    decisions = read_decisions(run, set(candidates))
    decided = {member for decision in decisions for member in decision.members}
    unplaced = []
    for candidate_id, candidate in candidates.items():
        if candidate_id in decided:
            continue
        section, shortfall = placement(candidate)
        if candidate_id.startswith(WORKFLOW_IDS) or (candidate.visible and section == "trusted"):
            unplaced.append(candidate_id)
            continue
        entry = {"id": candidate_id, **asdict(candidate), "sources": candidate.distinct_sources}
        if shortfall:
            entry["shortfall"] = shortfall
        sections[section].append(entry)

    trusted = sections["trusted"]
    return {
        "repos": reviews["repos"],
        "window": transcripts["window"],
        "foundry_commit": foundry_commit(root),
        "min_sources": MIN_SOURCES,
        "sources": {
            "pull_requests": reviews["pull_requests_with_comments"],
            "review_comments": reviews["comments"],
            "sessions": transcripts["sessions"],
            "sessions_by_host": transcripts["by_host"],
            "sessions_per_model": transcripts["sessions_per_model"],
        },
        "counts": {
            "decisions": len(decisions),
            **{action: sum(1 for entry in trusted if entry["action"] == action) for action in ACTIONS},
        },
        "coverage": coverage_notes(transcripts, reviews, routed, unmatched),
        "unplaced": unplaced,
        "decisions": [decision_entry(decision, candidates) for decision in decisions],
        "trusted": group(trusted),
        "obsolete": group(sections["obsolete"]),
        "watching": group(sections["watching"]),
    }


def render(report: dict[str, Any], page_format: str) -> str:
    if report["unplaced"]:
        raise SystemExit(f"decisions.json: no decision names {', '.join(report['unplaced'])}")
    template_path = TEMPLATES / TEMPLATE_FILES[page_format]
    template = template_path.read_text(encoding="utf-8")
    if template.count(REPORT_TOKEN) != 1:
        raise SystemExit(f"{template_path}: expected {REPORT_TOKEN} exactly once")
    payload = json.dumps(page_data(report), indent=2)
    if page_format == "html":
        payload = payload.replace("<", "\\u003c")
    title = f"{' and '.join(repo.split('/')[-1] for repo in report['repos'])} guidance retro"
    return template.replace(TITLE_TOKEN, title).replace(REPORT_TOKEN, payload)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path)
    parser.add_argument("--format", choices=sorted([*TEMPLATE_FILES, "json"]), required=True)
    args = parser.parse_args(argv)
    require_foundry(Path.cwd())
    report = build_report(args.run, Path.cwd())
    sys.stdout.write(json.dumps(report, indent=2) + "\n" if args.format == "json" else render(report, args.format))
    return 0


if __name__ == "__main__":
    sys.exit(main())
