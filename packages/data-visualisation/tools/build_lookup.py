"""Build references/lookup.md from plan.json, book.json, idiom-boxes.md and tools/lookup_concepts.md.

Run from anywhere: uv run tools/build_lookup.py. lookup_concepts.md holds the hand-written concept rows.
"""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
references = root / ".apm/skills/data-visualisation/references"
plan = json.loads((root / "provenance/plan.json").read_text())
book = json.loads((root / "provenance/book.json").read_text())
LIGATURES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"}


def clean(text: str) -> str:
    for lig, plain in LIGATURES.items():
        text = text.replace(lig, plain)
    return text.replace("’", "'")


def rel(path: str) -> str:
    return path.removeprefix("references/")


def cite(span) -> str:
    a, b = span
    return f"[p.{a}]" if a == b else f"[pp.{a}-{b}]"


toc = {t["id"]: t for t in book["toc"]}
boxes = dict(re.findall(r'<a id="(.*?)"></a>\n\n## (.*)', (references / "idiom-boxes.md").read_text()))


def idiom_name(card) -> str:
    if card["slug"] in boxes:
        return clean(boxes[card["slug"]])
    names = [toc[t]["title"] for t in card.get("toc", []) if t in toc]
    return clean(names[0]) if names else card["slug"].replace("-", " ").capitalize()


out = ["""# Lookup

## Idioms

| Idiom | Section | Box | Pages |
| --- | --- | --- | --- |"""]
cards = [{**c, "slug": c["id"].removeprefix("idiom:")} for c in plan["idiom_cards"]]
for card in sorted(cards, key=lambda c: idiom_name(c).lower()):
    section = f"[{toc[card['section']]['number']}]({rel(plan['entries'][card['section']])})"
    box = f"[box](idiom-boxes.md#{card['slug']})" if card["slug"] in boxes else ""
    out.append(f"| {idiom_name(card)} | {section} | {box} | {cite(card['pdf_pages'])} |")
out.append("""
## Concepts

| Concept | Section | Pages |
| --- | --- | --- |""")
out.append((root / "tools/lookup_concepts.md").read_text().rstrip())
out.append("\n## Sections")
for file in plan["files"]:
    entry = toc[file["id"]]
    if file["kind"] == "chapter-node":
        out.append(f"\n### {entry['number']} {clean(entry['title'])}\n")
    elif file["kind"].endswith("-leaf"):
        out.append(f"- [{entry['number']} {clean(entry['title'])}]({rel(file['path'])}) {cite(file['pdf_pages'])}")
(references / "lookup.md").write_text("\n".join(out) + "\n")
