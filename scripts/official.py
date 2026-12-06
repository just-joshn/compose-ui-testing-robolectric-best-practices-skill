"""Shared definitions: the official-source boundary, the page cache, and text normalization."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "compose-ui-testing-robolectric-best-practices"
OPERATIONS = Path("operations")
LEDGER = ROOT / "verification"
CACHE = ROOT / ".cache" / "sources"
FENCE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(?![`~])[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*(?=\n|\Z)", re.M | re.S)
H2 = re.compile(r"^[ \t]{0,3}##[ \t]+(.+)$", re.M)
SOURCE_LINK = r"\[[^\]\n]+\]\((https://[^)\s]+)\)"
SOURCE_LIST = re.compile(rf"{SOURCE_LINK}(?:, {SOURCE_LINK})*")
_LINES = [l.strip() for l in (ROOT / "sources.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
PREFIXES = [l.rstrip("/") for l in _LINES if not l.startswith("!")]
EXCLUDED = [l[1:].rstrip("/") for l in _LINES if l.startswith("!")]


def canonical(url):
    return url.split("#")[0].split("?")[0].rstrip("/.,;:")


def is_allowed(url):
    url = canonical(url)
    def under(prefixes):
        return any(url == p or url.startswith(p + "/") for p in prefixes)
    return under(PREFIXES) and not under(EXCLUDED)


def cache_file(url):
    return CACHE / (hashlib.sha1(canonical(url).encode()).hexdigest() + ".txt")


def rendered_file(url):
    return cache_file(url).with_suffix(".html.txt")


def page_texts(url):
    """The page as markdown source and, where saved, as rendered article text (keeps link words)."""
    return [p.read_text() for p in (cache_file(url), rendered_file(url)) if p.exists()]


def guidance_sections(text):
    masked = FENCE.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), text)
    headings = [*H2.finditer(masked), None]
    for heading, next_heading in zip(headings, headings[1:]):
        end = next_heading.start() if next_heading else len(text)
        first_line = text[heading.end():end].lstrip("\n").split("\n", 1)[0]
        if first_line.startswith("Sources:"):
            yield heading[1].strip(), first_line.removeprefix("Sources:").strip(), heading.start(), end


def prose(text):
    text = re.sub(r"\[([^\]\n]+)\]\((?:[^()\n]|\([^()\n]*\))*\)", r"\1", text)
    text = re.sub(r"(?m)^[ \t]{0,3}>[ \t]?(?:\[!NOTE\][ \t]*)?", "", text)
    text = re.sub(r"^[ \t]*(?:[-*]|\d+\.)\s+", "", text)
    pieces = re.split(r"`([^`\n]+)`", text)
    for index in range(0, len(pieces), 2):
        unbolded = re.sub(r"\*\*([^*\n]+)\*\*", r"\1", pieces[index])
        pieces[index] = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", unbolded)
    return re.sub(r"\s+", " ", "".join(pieces)).strip()


def technical_references(skill):
    return {
        path for path in skill.rglob("*.md")
        if path != skill / "SKILL.md" and not path.is_relative_to(skill / OPERATIONS)
    }


def cited_urls():
    urls = set()
    for md in technical_references(SKILL) | {SKILL / "SKILL.md"}:
        prose = FENCE.sub("", md.read_text())
        prose = re.sub(r"`[^`\n]*`", "", prose)
        urls.update(re.findall(r"https?://[^\s)>`\"']+", prose))
    for led in LEDGER.rglob("*.json"):
        for unit in json.loads(led.read_text())["units"]:
            urls.add(unit["url"])
    return {canonical(u) for u in urls}
