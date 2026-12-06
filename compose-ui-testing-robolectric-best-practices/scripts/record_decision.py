#!/usr/bin/env python3
"""Append one decision to a single-writer operational record."""

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path


def cell(value):
    value = re.sub(r"[\t\r\n]+", " ", value).strip()
    if value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    fields = ("stage", "decision", "rationale", "evidence", "result")
    for field in fields:
        parser.add_argument(field)
    args = parser.parse_args()

    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    row = [timestamp, *(cell(getattr(args, field)) for field in fields)]
    with args.record.open("a", encoding="utf-8", newline="\n") as record:
        if record.tell() == 0:
            record.write("\t".join(("timestamp", *fields)) + "\n")
        record.write("\t".join(row) + "\n")


if __name__ == "__main__":
    main()
