#!/usr/bin/env python3
"""Validate the skill: frontmatter, links, anchors, required sections, and official-only sources."""
import re
import sys

import yaml

from official import FENCE, H2, ROOT, SKILL, LEDGER, is_allowed
from verify_claims import units

UNVERIFIED_SECTION_LINE = {
    "Table of Contents": re.compile(r"\d+\. \[[^\]]+\]\(#[\w-]+\)"),
    "Related References": re.compile(r"- \[[^\]]+\]\((?!https?:)[^)\s]+\.md(?:#[\w-]+)?\)"),
    "Sources": re.compile(r"- https?://\S+"),
}
SKILL_REQUIRED = ["Activity-based reference guide", "Quick decision tree",
                  "Official documentation", "Test validation loop"]

LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
URL = re.compile(r"https?://[^\s)>`\"']+")
REFERENCE_PATH = re.compile(r"[\w-]+/[\w-]+\.md")


def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def reference_sections(text):
    parts = H2.split(FENCE.sub("<code block>", text))
    sections = {}
    for heading, body in zip(parts[1::2], parts[2::2]):
        sections.setdefault(heading.strip(), []).append(
            [line for line in body.splitlines() if line.strip()]
        )
    return sections


def anchors(path):
    text = FENCE.sub("", path.read_text())
    return {slug(title): title for title in re.findall(r"^#{1,6} (.+)$", text, re.M)}


def section_errors(md, text):
    sections = reference_sections(text)
    for section, shape in UNVERIFIED_SECTION_LINE.items():
        bodies = sections.get(section, [])
        if not bodies:
            yield f"missing '## {section}'"
            continue
        if len(bodies) > 1:
            yield f"duplicate '## {section}'"
        for body in bodies:
            if not body:
                yield f"empty '## {section}'"
            for line in body:
                if not shape.fullmatch(line):
                    yield f"'## {section}' may only hold links, not: {line[:80]}"
                    continue
                if section == "Sources":
                    continue
                label, target = LINK.search(line).groups()
                file_part, _, fragment = target.partition("#")
                dest = (md.parent / file_part).resolve() if file_part else md
                if not dest.is_relative_to(SKILL) or not dest.is_file():
                    yield f"'## {section}' must link to a skill reference: {target}"
                    continue
                headings = anchors(dest)
                title = headings.get(fragment) if fragment else next(iter(headings.values()), None)
                if not title or label.casefold() != title.casefold():
                    yield f"'## {section}' link label must match its heading: {line[:80]}"


def frontmatter_errors(text):
    head = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not head:
        yield "SKILL.md: missing frontmatter"
        return
    try:
        fields = yaml.safe_load(head[1])
    except yaml.YAMLError as error:
        yield f"SKILL.md: invalid YAML frontmatter: {error}"
        return
    if not isinstance(fields, dict):
        yield "SKILL.md: frontmatter must be a YAML mapping"
        return
    if fields.get("name") != SKILL.name:
        yield f"SKILL.md: name must be {SKILL.name}"
    description = fields.get("description")
    if not isinstance(description, str) or not description.strip():
        yield "SKILL.md: missing description"
    elif len(description) > 1024:
        yield "SKILL.md: description exceeds 1024 characters"
    if fields.get("disable-model-invocation") is True or fields.get("opencode/autoinvoke") is False:
        yield "SKILL.md: automatic invocation must be enabled"


def main():
    errors = []
    license_file = SKILL / "LICENSE"
    if not license_file.is_file() or license_file.read_bytes() != (ROOT / "LICENSE").read_bytes():
        errors.append("The installed skill must contain the repository's MIT license")
    skill_md = SKILL / "SKILL.md"
    skill_text = skill_md.read_text()
    errors.extend(frontmatter_errors(skill_text))

    headings = re.findall(r"^## (.+)$", FENCE.sub("", skill_text), re.M)
    if headings != SKILL_REQUIRED:
        errors.append("SKILL.md: activity guide, decision tree, sources, or validation loop missing or out of order")
    activity_guide, _, decision_tree = skill_text.partition("## Quick decision tree")
    routes = {target.partition("#")[0] for _, target in LINK.findall(activity_guide)}
    tree_paths = set(REFERENCE_PATH.findall(decision_tree.split("## ", 1)[0]))
    if not tree_paths:
        errors.append("SKILL.md: quick decision tree has no reference paths")
    for path in sorted(tree_paths - routes):
        errors.append(f"SKILL.md: decision tree path is not in the activity guide: {path}")

    references = set(SKILL.rglob("*.md")) - {skill_md}
    reference_paths = {md.relative_to(SKILL).as_posix() for md in references}
    for row in activity_guide.splitlines():
        if not row.startswith("| **"):
            continue
        targets = {target.partition("#")[0] for _, target in LINK.findall(row)}
        if not targets or targets - reference_paths:
            errors.append(f"SKILL.md: activity must link to local references: {row.split('|')[1].strip()}")
    expected_ledgers = {
        LEDGER / (md.relative_to(SKILL).as_posix() + ".json")
        for md in references if units(md.read_text())
    }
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
            errors.extend(f"{rel}: {error}" for error in section_errors(md, text))
            if md.relative_to(SKILL).as_posix() not in routes:
                errors.append(f"{rel}: not linked from the activity guide")
        for _, target in LINK.findall(prose):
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
