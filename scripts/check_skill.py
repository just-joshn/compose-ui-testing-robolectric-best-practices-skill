#!/usr/bin/env python3
"""Validate the skill: frontmatter, links, anchors, required sections, and official-only sources."""
import re
import sys

import yaml

from official import FENCE, H2, LEDGER, OPERATIONS, ROOT, SKILL, is_allowed, technical_references
from verify_claims import units

UNVERIFIED_SECTION_LINE = {
    "Table of Contents": re.compile(r"\d+\. \[[^\]]+\]\(#[\w-]+\)"),
    "Related References": re.compile(r"- \[[^\]]+\]\((?!https?:)[^)\s]+\.md(?:#[\w-]+)?\)"),
    "Sources": re.compile(r"- https?://\S+"),
}
SKILL_REQUIRED = ["Operating policy", "Activity-based reference guide", "Quick decision tree",
                  "Official documentation", "Gradle verification"]

LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
URL = re.compile(r"https?://[^\s)>`\"']+")
REFERENCE_PATH = re.compile(r"[\w-]+/[\w-]+\.md")
RULE_ROW = re.compile(r"^\| (G\d{2}) \| ([^|\n]+) \| ([^|\n]+) \|$", re.M)
SECTION_NUMBER = re.compile(r"^(\d+)\. .+$")
WORK_ITEM = re.compile(r"^(\d+)\. ")
OPERATING_SECTIONS = {
    "procedures.md": range(1, 23),
    "mechanisms.md": range(27, 43),
    "assurance.md": (*range(50, 56), *range(57, 64)),
    "host.md": (*range(45, 50), 56, *range(64, 67)),
}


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


def operation_errors(policy, operations):
    policy_links = {target for _, target in LINK.findall(policy)}
    for name in (*OPERATING_SECTIONS, "governance.md"):
        link = (OPERATIONS / name).as_posix()
        if link not in policy_links:
            yield f"SKILL.md: operating policy must link to {link}"
        if name not in operations:
            yield f"missing operating binding {link}"

    for name, expected in OPERATING_SECTIONS.items():
        if name not in operations:
            continue
        headings = H2.findall(FENCE.sub("", operations[name]))
        numbers = [int(match[1]) for title in headings if (match := SECTION_NUMBER.fullmatch(title))]
        if len(numbers) != len(headings) or numbers != list(expected):
            yield f"{name}: expected operating sections in order: {', '.join(map(str, expected))}"
        for title, bodies in reference_sections(operations[name]).items():
            if not all(bodies):
                yield f"{name}: empty operating section {title}"
            if name == "procedures.md":
                items = [int(match[1]) for body in bodies for line in body if (match := WORK_ITEM.match(line))]
                if len(items) < 2 or items != list(range(1, len(items) + 1)):
                    yield f"{name}: {title} requires ordered work items starting at 1"

    rules = [f"G{number:02}" for number in range(1, 25)]
    bindings = [
        rule for rule, trigger, action in RULE_ROW.findall(operations.get("governance.md", ""))
        if trigger.strip() and action.strip()
    ]
    if bindings != rules:
        yield "governance.md: bindings must cover each governing rule in order"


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
        errors.append("SKILL.md: operating policy, activity guide, decision tree, sources, or Gradle verification missing or out of order")
    sections = reference_sections(skill_text)
    policy = "\n".join(sections.get("Operating policy", [[]])[0])
    operations = {md.name: md.read_text() for md in (SKILL / OPERATIONS).glob("*.md")}
    errors.extend(operation_errors(policy, operations))
    activity_guide = "\n".join(sections.get("Activity-based reference guide", [[]])[0])
    _, _, decision_tree = skill_text.partition("## Quick decision tree")
    routes = {target.partition("#")[0] for _, target in LINK.findall(activity_guide)}
    tree_paths = set(REFERENCE_PATH.findall(decision_tree.split("## ", 1)[0]))
    if not tree_paths:
        errors.append("SKILL.md: quick decision tree has no reference paths")
    for path in sorted(tree_paths - routes):
        errors.append(f"SKILL.md: decision tree path is not in the activity guide: {path}")

    references = technical_references(SKILL)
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

    operation_files = {SKILL / OPERATIONS / name for name in operations}
    for md in sorted(references | operation_files | {skill_md, ROOT / "README.md"}):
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
            if md in operation_files | {skill_md} and not dest.is_relative_to(SKILL):
                errors.append(f"{rel}: operating link must stay inside the installed skill: {target}")
            elif not dest.exists():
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
