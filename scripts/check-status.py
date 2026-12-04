#!/usr/bin/env python3
"""Runbooks carry a status line."""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUS_RE = re.compile(r"^\*\*Status:\*\*|^Status:", re.MULTILINE)


def missing_status(path):
    """True when the file has no status line."""
    return not STATUS_RE.search(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dir", default=str(ROOT / "runbooks"))
    args = parser.parse_args(argv)
    directory = Path(args.dir)
    bad = []
    if directory.is_dir():
        for doc in sorted(directory.rglob("*.md")):
            if missing_status(doc):
                bad.append(doc.name)
    if bad:
        for name in bad:
            print(f"runbook without a status line: {name}", file=sys.stderr)
        return 1
    print("runbooks carry status lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
