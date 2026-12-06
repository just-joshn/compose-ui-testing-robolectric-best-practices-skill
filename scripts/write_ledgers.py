#!/usr/bin/env python3
"""Rewrite verification ledgers from the references, then check them with verify_claims.py.

Each excerpt keeps its recorded source if it still verifies there, or takes the first listed
source where it verifies.

Usage: write_ledgers.py [skill-relative file ...]
"""
import json
import sys

from official import LEDGER, SKILL, canonical, technical_references
from verify_claims import locate, official_pages, source_urls, units


def main(argv):
    files = argv or sorted(str(p.relative_to(SKILL)) for p in technical_references(SKILL))
    unmatched = 0
    for rel in files:
        text = (SKILL / rel).read_text()
        excerpts = units(text)
        if not excerpts:
            continue
        path = LEDGER / (rel + ".json")
        old = {e["text"]: canonical(e["url"]) for e in json.loads(path.read_text())["units"]} if path.exists() else {}
        listed = source_urls(text)
        rows = []
        for excerpt in excerpts:
            candidates = dict.fromkeys([old.get(excerpt.text), *listed])
            url = next((u for u in candidates if u in listed and not locate(excerpt, official_pages(u))[0]), None)
            if url is None:
                unmatched += 1
                print(f"{rel}: {excerpt.text.splitlines()[0][:100]}")
            rows.append({"text": excerpt.text, "url": url or old.get(excerpt.text) or next(iter(listed), "")})
        path.write_text(json.dumps({"units": rows}, ensure_ascii=False, indent=2) + "\n")
    print(f"{unmatched} excerpt(s) verify on no listed source")
    return 1 if unmatched else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
