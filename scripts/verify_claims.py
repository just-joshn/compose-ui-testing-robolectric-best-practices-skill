#!/usr/bin/env python3
"""Verify reference excerpts against current official pages. Run fetch_sources.py first."""
import json
import re
import sys
import textwrap
from functools import lru_cache

from official import FENCE, H2, LEDGER, SKILL, canonical, is_allowed, page_texts, prose

EXEMPT_SECTIONS = {"Table of Contents", "Related References", "Sources"}
SOURCE_LINE = re.compile(r"^- (https?://\S+)$", re.M)
HEADING = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+", re.M)
PARAGRAPH = re.compile(r"\n[ \t]*\n|\n(?=[ \t]*(?:#{1,6}|[-*]|\d+\.)[ \t])")
SOURCE_PARAGRAPH = re.compile(PARAGRAPH.pattern + r"|\n(?=[ \t]*\|)")
TABLE = re.compile(r"(?m)(?:^[ \t]*\|[^\n]*\|[ \t]*$\n?){2,}")
TABLE_SEPARATOR = re.compile(r"[ \t]*\|[\s|:-]+\|[ \t]*")


def units(text):
    section = ""
    start = 0
    for fence in [*FENCE.finditer(text), None]:
        end = fence.start() if fence else len(text)
        for part in re.split(r"(?m)(?=^[ \t]{0,3}#{1,6}[ \t]+)", text[start:end]):
            if HEADING.match(part):
                heading, _, part = part.partition("\n")
                h2 = H2.fullmatch(heading.strip())
                if h2:
                    section = h2[1].strip()
            if section not in EXEMPT_SECTIONS:
                for excerpt in PARAGRAPH.split(part.strip()):
                    if excerpt.strip():
                        kind = "table" if excerpt.lstrip().startswith("|") else "prose"
                        yield kind, excerpt.strip()
        if fence is None:
            break
        if section not in EXEMPT_SECTIONS:
            yield "code", fence[0].split("\n", 1)[1].rsplit("\n", 1)[0]
        start = end + len(fence[0])


def source_urls(text):
    parts = H2.split(FENCE.sub("", text))
    for heading, body in zip(parts[1::2], parts[2::2]):
        if heading.strip() == "Sources":
            return [canonical(url) for url in SOURCE_LINE.findall(body)]
    return []


def code_pattern(text):
    lines = textwrap.dedent(text).splitlines()
    first, *remaining = lines
    pattern = r"(?m)^([ \t]*)" + re.escape(first)
    for line in remaining:
        pattern += r"\n\1" + re.escape(line) if line else r"\n[ \t]*"
    return re.compile(pattern + r"(?=\n|\Z)")


def table_rows(text):
    lines = text.strip().splitlines()
    if len(lines) < 2 or not TABLE_SEPARATOR.fullmatch(lines[1]):
        return []
    return [tuple(prose(cell) for cell in line.strip().strip("|").split("|"))
            for line in [lines[0], *lines[2:]]]


@lru_cache(maxsize=None)
def official_pages(url):
    return [(page, [prose(part) for part in SOURCE_PARAGRAPH.split(page) if part.strip()])
            for page in page_texts(url)]


def is_verbatim(kind, text, pages):
    if not text.strip():
        return False
    if kind == "code":
        pattern = code_pattern(text)
        return any(pattern.search(page) for page, _ in pages)
    if kind == "table":
        rows = table_rows(text)
        return bool(rows) and any(
            table_rows(table[0])[:len(rows)] == rows
            for page, _ in pages for table in TABLE.finditer(page)
        )
    visible = prose(text)
    if not visible:
        return False
    pattern = re.compile(r"(?<!\w)" + re.escape(visible) + r"(?!\w)")
    return any(pattern.search(block) for _, blocks in pages for block in blocks)


def check_file(rel):
    markdown = (SKILL / rel).read_text()
    ledger = LEDGER / (rel + ".json")
    if not ledger.exists():
        return [f"{rel}: missing source ledger"]
    entries = json.loads(ledger.read_text())["units"]
    excerpts = list(units(markdown))
    listed = set(source_urls(markdown))
    problems = []
    if len(entries) != len(excerpts):
        problems.append(f"{rel}: {len(excerpts)} excerpts but {len(entries)} ledger entries")
    for index, ((kind, text), entry) in enumerate(zip(excerpts, entries), 1):
        label = f"{rel}, excerpt {index}"
        if set(entry) != {"text", "url"} or text != entry["text"]:
            problems.append(f"{label}: ledger must record the exact excerpt and its source")
            continue
        url = canonical(entry["url"])
        if not is_allowed(url) or url not in listed:
            problems.append(f"{label}: source must be official and listed: {url}")
        elif not (pages := official_pages(url)):
            problems.append(f"{label}: source not fetched: {url}")
        elif not is_verbatim(kind, text, pages):
            problems.append(f"{label}: nonverbatim {kind} on {url}: {text.splitlines()[0][:90]}")
    return problems


def main(argv):
    files = argv or sorted(str(p.relative_to(SKILL)) for p in SKILL.rglob("*.md") if p.name != "SKILL.md")
    problems = [problem for rel in files for problem in check_file(rel)]
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s) in {len(files)} file(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
