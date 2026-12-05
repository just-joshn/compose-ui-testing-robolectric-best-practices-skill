#!/usr/bin/env python3
"""Fetch the current text of every official page the skill cites into .cache/sources/.

Usage: fetch_sources.py [URL ...]   (no arguments: every URL cited by the skill or its ledgers)
"""
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from official import CACHE, cache_file, canonical, cited_urls, is_allowed, rendered_file

ROBOLECTRIC_RELEASES_API = "https://api.github.com/repos/robolectric/robolectric/releases"


def get(url):
    headers = {"User-Agent": "skill-source-check"}
    # Anonymous GitHub API calls share a small per-IP rate limit on CI runners; use the job token when present.
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def html_to_text(raw):
    raw = re.sub(r"(?is)<(script|style|nav|header|footer|noscript)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?is)<table\b[^>]*>.*?</table>", table_to_text, raw)
    raw = re.sub(r"(?is)<h([1-6])\b[^>]*>(.*?)</h\1>", heading_to_text, raw)
    raw = re.sub(r"(?i)</?(?:p|li|ul|ol|dl|dt|dd)\b[^>]*>", "\n\n", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(div|pre)>", "\n", raw)
    return html.unescape(re.sub(r"<[^>]+>", "", raw))


def heading_to_text(match):
    return f"\n\n{'#' * int(match[1])} " + html.escape(" ".join(html_to_text(match[2]).split())) + "\n\n"


def table_to_text(match):
    cells = [re.findall(r"(?is)<(t[hd])\b[^>]*>(.*?)</t[hd]>", row) for row in re.findall(r"(?is)<tr\b[^>]*>(.*?)</tr>", match[0])]
    cells = [row for row in cells if row]
    if not cells:
        return "\n\n"
    rows = [[" ".join(html_to_text(text).split()) for _, text in row] for row in cells]
    if not all(tag.lower() == "th" for tag, _ in cells[0]):
        rows.insert(0, [""] * len(rows[0]))
    rows.insert(1, ["---"] * len(rows[0]))
    return "\n\n" + html.escape("\n".join("| " + " | ".join(row) + " |" for row in rows)) + "\n\n"


def article_text(raw):
    """The rendered article, so link text that the markdown export drops is kept."""
    m = re.search(r"(?is)<article\b.*?</article>", raw)
    return html_to_text(m.group(0) if m else raw)


def fetch(url):
    if "/releases/tag/" in url and url.startswith("https://github.com/robolectric/robolectric/"):
        tag = url.rsplit("/", 1)[1]
        r = json.loads(get(f"{ROBOLECTRIC_RELEASES_API}/tags/{tag}"))
        return f"# {r['name'] or r['tag_name']} ({r['published_at']})\n{r['body'] or ''}"
    markdown_url = None
    if url.startswith("https://developer.android.com/"):
        markdown_url = url + ".md.txt"
    elif url.startswith("https://docs.gradle.org/"):
        markdown_url = url.removesuffix(".html") + ".md"
    if markdown_url:
        try:
            return get(markdown_url)
        except urllib.error.HTTPError as exc:
            if exc.code not in (403, 404, 410):
                raise
    return html_to_text(get(url))


def fetch_page(url):
    if not is_allowed(url):
        return f"not an official source: {url}"
    try:
        cache_file(url).write_text(fetch(url))
        if url.startswith("https://developer.android.com/"):
            rendered_file(url).write_text(article_text(get(url)))
    except Exception as exc:
        return f"{url}: {exc}"
    return None


def main(argv):
    urls = sorted({canonical(u) for u in argv} or cited_urls())
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        failed = [error for error in pool.map(fetch_page, urls) if error]
    for line in failed:
        print(line)
    print(f"fetched {len(urls) - len(failed)}/{len(urls)} pages")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
