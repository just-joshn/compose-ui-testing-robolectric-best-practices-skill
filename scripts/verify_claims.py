#!/usr/bin/env python3
"""Verify the bundled references against the cached text of official pages.

Each prose unit and code block needs source quotes in verification/<file>.json.
The quotes and the reference text must appear on the cited pages. An adapted
example has its own ledger entries and must cite at least two official sources.
Run scripts/fetch_sources.py first.

Usage: verify_claims.py [skill-relative file ...]
"""
import json
import re
import sys

from official import CACHE, H2, LEDGER, SKILL, canonical, is_allowed, normalize, page_texts

EXEMPT_SECTIONS = {"Table of Contents", "Related References", "Sources"}
MIN_QUOTE = 15
DIRECTIVE = re.compile(r"(?i)\b(should|must|avoid|never|always|prefer|recommend\w*|discourag\w*|encourag\w*|"
                       r"don't|do not|best practice\w*|anti-pattern\w*|instead)\b")
IDENT = re.compile(r"(?<![\w@])@?[A-Za-z_][A-Za-z0-9_]*")
DECL = re.compile(r"\b(?:fun|val|var|class|object|interface|typealias)\s+(?:<[^>]*>\s*)?(?:[A-Za-z_][\w.]*\.)?([A-Za-z_]\w*)")
PARAM = re.compile(r"[({,]\s*([a-z_]\w*)\s*(?::|->)")


def units(text):
    """Split a markdown file into claim units: (kind, text)."""
    out = []
    lines = text.splitlines()
    i, section = 0, ""
    para = []

    def flush():
        if para:
            out.append(("prose", " ".join(para)))
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("#"):
            flush()
            heading = H2.fullmatch(line)
            if heading:
                section = heading[1].strip()
            i += 1
            continue
        exempt = section in EXEMPT_SECTIONS
        if line.lstrip().startswith(("```", "~~~")):
            flush()
            fence = line.lstrip()[:3]
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith(fence):
                j += 1
            if not exempt:
                out.append(("code", "\n".join(lines[i + 1 : j])))
            i = j + 1
            continue
        if not line.strip():
            flush()
        elif exempt:
            pass
        elif line.lstrip().startswith("|"):
            flush()
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            is_sep = re.fullmatch(r"\s*\|[\s|:-]+\|\s*", line)
            is_header = re.fullmatch(r"\s*\|[\s|:-]+\|\s*", nxt)
            if not (is_sep or is_header):
                out.append(("prose", line))
        elif re.match(r"\s*([-*]|\d+\.)\s", line):
            flush()
            item = [line]
            while i + 1 < len(lines) and lines[i + 1].startswith("  ") and lines[i + 1].strip() \
                    and not re.match(r"\s*([-*]|\d+\.)\s", lines[i + 1]):
                i += 1
                item.append(lines[i])
            out.append(("prose", " ".join(item)))
        else:
            para.append(line)
        i += 1
    flush()
    return [(k, t) for k, t in out if normalize(t)]


def api_tokens(code):
    code = re.sub(r"(?s)/\*.*?\*/", " ", code)
    code = re.sub(r"//[^\n]*", " ", code)
    declared = set(DECL.findall(code)) | set(PARAM.findall(code))
    declared |= set(re.findall(r"\b(\w+)\s*->", code))
    found = set()
    for tok in IDENT.findall(code):
        name = tok.lstrip("@")
        if name in declared or len(name) < 4:
            continue
        if tok.startswith("@") or re.search(r"[a-z][A-Z]", name) or re.match(r"[A-Z][a-z]", name):
            found.add(tok)
    return found


def sentences(text):
    """Split a prose unit into sentences and table cells; a bare code label such as `api`: is not a sentence."""
    text = re.sub(r"^\s*([-*]|\d+\.)\s+", "", text.strip())
    cells = [c.strip() for c in text.strip("|").split("|")] if text.startswith("|") else [text]
    out = []
    for cell in cells:
        cell = re.sub(r"^(`[^`]+`\s*)+:\s*", "", cell)
        for part in re.split(r"(?<=[.!?:])\s+(?=[A-Z`(])", cell):
            if not re.fullmatch(r"\s*(`[^`]+`\s*)+:?\s*", part):
                out.append(part)
    return out


def flat(text):
    return normalize(text).replace("*", "").rstrip(".:;, ")


def not_verbatim(kind, text, pages):
    if kind == "code":
        snippet = " ".join(text.split())
        return [] if any(snippet in " ".join(page.split()) for page in pages) else [text]
    page = " || ".join(flat(t) for t in pages)
    return [p for p in sentences(text) if len(flat(p)) > 12 and flat(p) not in page]


def check_file(rel, corpus):
    problems = []
    md = (SKILL / rel).read_text()
    led_path = LEDGER / (rel + ".json")
    if not led_path.exists():
        return [f"{rel}: missing source ledger"]
    ledger = json.loads(led_path.read_text())["units"]
    listed = {canonical(u) for u in re.findall(r"^- (https?://\S+)", md.partition("## Sources")[2], re.M)}
    by_text = {normalize(u["text"]): u for u in ledger}
    seen = set()
    for kind, text in units(md):
        key = normalize(text)
        seen.add(key)
        entry = by_text.get(key)
        short = key[:90]
        code = text if kind == "code" else " ".join(re.findall(r"`([^`]+)`", text))
        for tok in sorted(api_tokens(code)):
            if not re.search(r"(?<![\w@])" + re.escape(tok) + r"(?!\w)", corpus):
                problems.append(f"{rel}: identifier not in official pages: {tok} (in: {short[:50]})")
        if not entry or not entry.get("quotes"):
            problems.append(f"{rel}: unsupported {kind}: {short}")
            continue
        if kind == "prose" and DIRECTIVE.search(normalize(text)) and not any(
                DIRECTIVE.search(normalize(q["quote"])) for q in entry["quotes"]):
            problems.append(f"{rel}: directive with no directive in its quotes: {short}")
        urls = {canonical(q["url"]) for q in entry["quotes"]}
        if entry.get("adapted"):
            if len(urls) < 2:
                problems.append(f"{rel}: adapted example needs at least two sources: {short}")
            for url in sorted(urls - listed):
                problems.append(f"{rel}: adapted example cites {url}, which its Sources section does not list")
        else:
            pages = [t for url in urls for t in page_texts(url)]
            for piece in not_verbatim(kind, text, pages):
                problems.append(f"{rel}: not verbatim on its quoted pages: {flat(piece)[:90]}")
        for q in entry["quotes"]:
            url, quote = canonical(q["url"]), normalize(q["quote"])
            if not is_allowed(url):
                problems.append(f"{rel}: quote from non-official URL {url}")
            elif not page_texts(url):
                problems.append(f"{rel}: page not fetched {url}")
            elif len(quote) < MIN_QUOTE or not any(quote in normalize(t) for t in page_texts(url)):
                problems.append(f"{rel}: quote not on page {url}: {quote[:90]}")
    for key in by_text.keys() - seen:
        problems.append(f"{rel}: stale ledger entry: {key[:90]}")
    return problems


def main(argv):
    files = argv or sorted(p.relative_to(SKILL).as_posix()
                           for p in SKILL.rglob("*.md") if p != SKILL / "SKILL.md")
    corpus = "\n".join(p.read_text() for p in CACHE.glob("*.txt"))
    problems = []
    for rel in files:
        problems += check_file(rel, corpus)
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s) in {len(files)} file(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
