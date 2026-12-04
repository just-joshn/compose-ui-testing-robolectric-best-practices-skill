#!/usr/bin/env python3
"""Validate the skill: frontmatter, links, anchors, required sections, and official-only sources."""
import re
import sys

from official import ROOT, SKILL, LEDGER, is_allowed

REQUIRED = ["Table of Contents", "Related References", "Sources"]
UNVERIFIED_SECTION_LINE = {
    "Table of Contents": re.compile(r"\d+\. \[[^\]]+\]\(#[\w-]+\)"),
    "Related References": re.compile(r"- .*\]\((?!https?:)[^)\s]+\.md(?:#[\w-]+)?\).*"),
    "Sources": re.compile(r"- https?://\S+"),
}
SKILL_REQUIRED = ["Activity-Based Reference Guide", "Quick Decision Tree",
                  "Official Documentation", "Test Validation Loop"]

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
URL = re.compile(r"https?://[^\s)>`\"']+")
REFERENCE_PATH = re.compile(r"[\w-]+/[\w-]+\.md")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def section_lines(text, heading):
    match = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return [line for line in match.group(1).splitlines() if line.strip()] if match else []


def is_claim(line):
    rest = re.sub(r"`[^`\n]*`", "", LINK.sub("", line))
    return len(rest) > 90 or bool(re.search(r"[.!?]", rest))


def anchors(path):
    text = FENCE.sub("", path.read_text())
    return {slug(m.group(1)) for m in re.finditer(r"^#{1,6} (.+)$", text, re.M)}


def main():
    errors = []
    skill_md = SKILL / "SKILL.md"
    skill_text = skill_md.read_text()
    head = re.match(r"---\n(.*?)\n---\n", skill_text, re.S)
    if not head:
        errors.append("SKILL.md: missing frontmatter")
    else:
        fm = head.group(1)
        name = re.search(r"^name: (.+)$", fm, re.M)
        if not name or name.group(1).strip() != SKILL.name:
            errors.append(f"SKILL.md: name must be {SKILL.name}")
        if not re.search(r"^description: .+", fm, re.M):
            errors.append("SKILL.md: missing description")

    headings = re.findall(r"^## (.+)$", FENCE.sub("", skill_text), re.M)
    if headings != SKILL_REQUIRED:
        errors.append("SKILL.md: activity guide, decision tree, sources, or validation loop missing or out of order")
    activity_guide, _, decision_tree = skill_text.partition("## Quick Decision Tree")
    routes = {target.partition("#")[0] for target in LINK.findall(activity_guide)}
    tree_paths = set(REFERENCE_PATH.findall(decision_tree.split("## ", 1)[0]))
    if not tree_paths:
        errors.append("SKILL.md: quick decision tree has no reference paths")
    for path in sorted(tree_paths - routes):
        errors.append(f"SKILL.md: decision tree path is not in the activity guide: {path}")

    references = set(SKILL.rglob("*.md")) - {skill_md}
    expected_ledgers = {LEDGER / (md.relative_to(SKILL).as_posix() + ".json") for md in references}
    actual_ledgers = set(LEDGER.rglob("*.json"))
    for missing in sorted(expected_ledgers - actual_ledgers):
        errors.append(f"missing ledger {missing.relative_to(ROOT)}")
    for stale in sorted(actual_ledgers - expected_ledgers):
        errors.append(f"stale ledger {stale.relative_to(ROOT)}")

    for md in sorted(references | {skill_md, ROOT / "README.md"}):
        rel = md.relative_to(ROOT)
        text = md.read_text()
        prose = FENCE.sub("", text)
        if md in references:
            for section in REQUIRED:
                if not re.search(rf"^## {section}$", prose, re.M):
                    errors.append(f"{rel}: missing '## {section}'")
            if not section_lines(text, "Sources"):
                errors.append(f"{rel}: Sources section lists no URLs")
            for section, shape in UNVERIFIED_SECTION_LINE.items():
                for line in section_lines(text, section):
                    if not shape.fullmatch(line) or (section == "Related References" and is_claim(line)):
                        errors.append(f"{rel}: '## {section}' may only hold links, not: {line[:80]}")
            if md.relative_to(SKILL).as_posix() not in routes:
                errors.append(f"{rel}: not linked from the activity guide")
        for target in LINK.findall(prose):
            if target.startswith(("http://", "https://")):
                continue
            file_part, _, frag = target.partition("#")
            dest = (md.parent / file_part).resolve() if file_part else md
            if not dest.exists():
                errors.append(f"{rel}: broken link {target}")
            elif frag and dest.suffix == ".md" and frag not in anchors(dest):
                errors.append(f"{rel}: missing anchor {target}")
        if md.is_relative_to(SKILL):
            for url in URL.findall(re.sub(r"`[^`\n]*`", "", prose)):
                if not is_allowed(url):
                    errors.append(f"{rel}: URL is not an official source (sources.txt): {url}")

    for e in errors:
        print(e)
    print(f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
