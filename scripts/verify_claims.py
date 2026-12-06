#!/usr/bin/env python3
"""Verify excerpts and check adapted sections' citations. Run fetch_sources.py first.

Each excerpt is whole sentences, a whole table row set, or balanced code from one cited page.
A heading's code spans name what its excerpts describe, so they must appear in the source
section each excerpt comes from.
"""
import json
import re
import sys
import textwrap
from bisect import bisect_right
from collections import namedtuple
from functools import lru_cache

from official import (FENCE, H2, LEDGER, SKILL, SOURCE_LINK, SOURCE_LIST, canonical,
                      guidance_sections, is_allowed, page_texts, prose, technical_references)

EXEMPT_SECTIONS = {"Table of Contents", "Related References", "Sources"}
SOURCE_LINE = re.compile(r"^- (https?://\S+)$", re.M)
HEADING = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+", re.M)
PARAGRAPH = re.compile(r"\n[ \t]*\n|\n(?=[ \t]*(?:#{1,6}|[-*]|\d+\.)[ \t])")
SOURCE_PARAGRAPH = re.compile(PARAGRAPH.pattern + r"|\n(?=[ \t]*\|)")
TABLE = re.compile(r"(?m)(?:^[ \t]*\|[^\n]*\|[ \t]*$\n?){2,}")
TABLE_SEPARATOR = re.compile(r"[ \t]*\|[\s|:-]+\|[ \t]*")
CODE_SPAN = re.compile(r"`([^`\n]+)`")
LIST_ITEM = re.compile(r"[ \t]*(?:[-*]|\d+\.)[ \t]")
SENTENCE_END = re.compile(r"[.!?:][\"')\]]*$")
ABBREVIATION = re.compile(r"(?i)\b(?:e\.g|i\.e|etc|vs|cf)\.$")
DISCOURSE = re.compile(r"(?:However|Therefore|Thus|If not|Otherwise|Instead(?! of)|Rather(?! than)|Also|But|So|Then)\b")
PRONOUN = re.compile(r"(?:This|These|That|Those|They|It(?! is \w+ to\b))\b")

Excerpt = namedtuple("Excerpt", "kind text spans")
Block = namedtuple("Block", "text kind offset")
Page = namedtuple("Page", "raw blocks cuts flats")
Match = namedtuple("Match", "section offset block start end")


def items(text):
    """Headings and excerpts in reading order; a heading item has kind "heading"."""
    for _, _, start, end in reversed(list(guidance_sections(text))):
        text = text[:start] + text[end:]
    section, spans = "", ()
    start = 0
    for fence in [*FENCE.finditer(text), None]:
        end = fence.start() if fence else len(text)
        for part in re.split(r"(?m)(?=^[ \t]{0,3}#{1,6}[ \t]+)", text[start:end]):
            if HEADING.match(part):
                heading, _, part = part.partition("\n")
                h2 = H2.fullmatch(heading.strip())
                if h2:
                    section = h2[1].strip()
                spans = tuple(CODE_SPAN.findall(heading))
                yield Excerpt("heading", heading.strip(), spans)
            if section not in EXEMPT_SECTIONS:
                for excerpt in PARAGRAPH.split(part.strip()):
                    if excerpt.strip():
                        kind = "table" if excerpt.lstrip().startswith("|") else "prose"
                        yield Excerpt(kind, excerpt.strip(), spans)
        if fence is None:
            break
        if section not in EXEMPT_SECTIONS:
            yield Excerpt("code", fence[0].split("\n", 1)[1].rsplit("\n", 1)[0], spans)
        start = end + len(fence[0])


def units(text):
    return [item for item in items(text) if item.kind != "heading"]


def source_urls(text):
    parts = H2.split(FENCE.sub("", text))
    for heading, body in zip(parts[1::2], parts[2::2]):
        if heading.strip() == "Sources":
            return [canonical(url) for url in SOURCE_LINE.findall(body)]
    return []


def flat(text):
    return " ".join(prose(text).split())


def parse_page(raw):
    fences = [(m.start(), m.end()) for m in FENCE.finditer(raw)]
    masked = FENCE.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), raw)
    cuts = [0, *(m.start() for m in HEADING.finditer(masked) if m.start())]
    flats = [flat(raw[a:b]) for a, b in zip(cuts, [*cuts[1:], len(raw)])]
    blocks, position = [], 0
    for separator in [*SOURCE_PARAGRAPH.finditer(raw), None]:
        end = separator.start() if separator else len(raw)
        part = raw[position:end]
        if part.strip():
            offset = position + len(part) - len(part.lstrip())
            kind = ("code" if any(a <= offset < b for a, b in fences)
                    else "table" if part.lstrip().startswith("|") else "prose")
            blocks.append(Block(prose(part), kind, offset))
        if separator:
            position = separator.end()
    return Page(raw, blocks, cuts, flats)


@lru_cache(maxsize=None)
def official_pages(url):
    return [parse_page(raw) for raw in page_texts(url)]


def section_of(page, offset):
    return bisect_right(page.cuts, offset) - 1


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
    rows = []
    for line in [lines[0], *lines[2:]]:
        cells = [prose(cell) for cell in line.strip().strip("|").split("|")]
        while cells and not cells[-1]:
            cells.pop()
        rows.append(tuple(cells))
    return rows


def starts_sentence(block, start):
    before = block[:start]
    return not before or (before[-1].isspace() and bool(SENTENCE_END.search(before.rstrip()))
                          and not ABBREVIATION.search(before.rstrip()))


def ends_sentence(block, end, visible):
    return end == len(block) or (block[end].isspace() and bool(SENTENCE_END.search(visible))
                                 and not ABBREVIATION.search(visible))


def matches(kind, text, page):
    """Every place on the page where the excerpt appears whole."""
    if kind == "code":
        if not text.strip() or any(text.count(a) != text.count(b) for a, b in ("()", "[]", "{}")):
            return
        for m in code_pattern(text).finditer(page.raw):
            yield Match(section_of(page, m.start()), m.start(), None, 0, 0)
    elif kind == "table":
        rows = table_rows(text)
        if len(rows) < 2:
            return
        for table in TABLE.finditer(page.raw):
            source = table_rows(table[0])
            remaining = iter(source[1:])
            if source[:1] == rows[:1] and all(row in remaining for row in rows[1:]):
                yield Match(section_of(page, table.start()), table.start(), None, 0, 0)
    elif visible := prose(text):
        pattern = re.compile(re.escape(visible))
        for index, block in enumerate(page.blocks):
            if block.kind != "prose":
                continue
            for m in pattern.finditer(block.text):
                if starts_sentence(block.text, m.start()) and ends_sentence(block.text, m.end(), visible):
                    yield Match(section_of(page, block.offset), block.offset, index, m.start(), m.end())


def names_section(spans, page, match):
    section = page.flats[match.section]
    return all(re.search(r"(?<!\w)" + re.escape(" ".join(span.split())) + r"(?!\w)", section) for span in spans)


def follows(previous, match, page):
    """The previous excerpt supplies this one's antecedent, just before it in the same source section."""
    if previous.section != match.section:
        return False
    if match.start:
        return previous.block == match.block and not page.blocks[match.block].text[previous.end:match.start].strip()
    return previous.offset < match.offset


def locate(excerpt, pages):
    """(problem, matches) for one excerpt, as (page index, Match) pairs."""
    found = [(i, m) for i, page in enumerate(pages) for m in matches(excerpt.kind, excerpt.text, page)]
    if not found:
        return f"nonverbatim {excerpt.kind}", []
    named = [(i, m) for i, m in found if names_section(excerpt.spans, pages[i], m)]
    if not named:
        return f"heading {', '.join(excerpt.spans)} is not in the source section of", []
    return None, named


def with_antecedent(excerpt, found, pages, before, after):
    """Matches whose opening connective or pronoun refers to something the reader also has.

    A discourse connective needs the sentence before it. A pronoun can also refer to the API
    its heading names, or to the table or code that follows it in the source.
    """
    opening = prose(excerpt.text)
    if not (DISCOURSE.match(opening) or PRONOUN.match(opening) and not excerpt.spans):
        return found
    def ok(i, m):
        if any(j == i and follows(p, m, pages[i]) for j, p in before):
            return True
        return bool(PRONOUN.match(opening)) and any(
            j == i and n.block is None and n.section == m.section and n.offset > m.offset for j, n in after)
    return [(i, m) for i, m in found if ok(i, m)]


def is_lead_in(item):
    return item.kind == "prose" and prose(item.text).endswith(":")


def introduces(item):
    return item is not None and (item.kind in ("code", "table") or
                                 (item.kind == "prose" and bool(LIST_ITEM.match(item.text))))


def check_file(rel):
    markdown = (SKILL / rel).read_text()
    sequence = list(items(markdown))
    excerpts = [item for item in sequence if item.kind != "heading"]
    ledger = LEDGER / (rel + ".json")
    if excerpts and not ledger.exists():
        return [f"{rel}: missing source ledger"]
    entries = json.loads(ledger.read_text())["units"] if excerpts else []
    adaptations = list(guidance_sections(markdown))
    if not excerpts and not adaptations:
        return [f"{rel}: reference has no excerpts or adapted guidance"]
    listed = set(source_urls(markdown))
    problems = []
    for title, citations, _, _ in adaptations:
        if not SOURCE_LIST.fullmatch(citations):
            problems.append(f"{rel}: '{title}' needs a Sources: line with official Markdown links")
            continue
        for url in re.findall(SOURCE_LINK, citations):
            url = canonical(url)
            if not is_allowed(url) or url not in listed:
                problems.append(f"{rel}: '{title}' source must be official and listed: {url}")
            elif not page_texts(url):
                problems.append(f"{rel}: '{title}' source not fetched: {url}")
    if len(entries) != len(excerpts):
        problems.append(f"{rel}: {len(excerpts)} excerpts but {len(entries)} ledger entries")
    for item, after in zip(sequence, [*sequence[1:], None]):
        if item.kind == "heading" and item.spans and (after is None or after.kind == "heading"):
            problems.append(f"{rel}: heading names code but heads no excerpt: {item.text}")
        if is_lead_in(item) and not introduces(after):
            problems.append(f"{rel}: lead-in introduces nothing: {item.text.splitlines()[0][:90]}")
    located, group = [], 0
    for item in sequence:
        if item.kind == "heading":
            group += 1
            continue
        if len(located) == len(entries):
            break
        index, entry = len(located) + 1, entries[len(located)]
        label = f"{rel}, excerpt {index}"
        url = canonical(entry.get("url", ""))
        problem, found = "", []
        if set(entry) != {"text", "url"} or item.text != entry["text"]:
            problems.append(f"{label}: ledger must record the exact excerpt and its source")
        elif not is_allowed(url) or url not in listed:
            problems.append(f"{label}: source must be official and listed: {url}")
        elif not (pages := official_pages(url)):
            problems.append(f"{label}: source not fetched: {url}")
        else:
            problem, found = locate(item, pages)
            if problem:
                problems.append(f"{label}: {problem} {url}: {item.text.splitlines()[0][:90]}")
        located.append((item, url, group, found, label))
    for position, (item, url, group, found, label) in enumerate(located):
        if not found:
            continue
        def neighbour(offset):
            other = located[position + offset] if 0 <= position + offset < len(located) else None
            return other[3] if other and other[1] == url and other[2] == group else []
        if not with_antecedent(item, found, official_pages(url), neighbour(-1), neighbour(1)):
            problems.append(f"{label}: needs what it refers to beside it {url}: {item.text.splitlines()[0][:90]}")
    return problems


def main(argv):
    files = argv or sorted(str(p.relative_to(SKILL)) for p in technical_references(SKILL))
    problems = [problem for rel in files for problem in check_file(rel)]
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s) in {len(files)} file(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
