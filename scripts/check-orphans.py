#!/usr/bin/env python3
"""Live docs with zero referrers are stale.

Every markdown file under rules/, runbooks/ and docs/ must be referenced by at
least one other file in the repo. Entry-point docs (AGENTS.md, HARNESS.md,
README.md, ARCHIVE.md) are exempt.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCAN_DIRS = ("rules", "runbooks", "docs")
EXEMPT = {"AGENTS.md", "HARNESS.md", "README.md", "ARCHIVE.md"}


def referrer_count(doc, root):
    """How many other markdown files mention this doc by name or relative path."""
    name = doc.name
    rel = doc.relative_to(root).as_posix()
    count = 0
    for other in Path(root).rglob("*.md"):
        if other == doc or ".git" in other.parts:
            continue
        try:
            text = other.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if name in text or rel in text:
            count += 1
    return count


def find_orphans(root):
    """Live docs (under SCAN_DIRS) with no referrers, as relative paths."""
    root = Path(root)
    orphans = []
    for directory in SCAN_DIRS:
        base = root / directory
        if not base.is_dir():
            continue
        for doc in sorted(base.rglob("*.md")):
            if doc.name in EXEMPT:
                continue
            if referrer_count(doc, root) == 0:
                orphans.append(doc.relative_to(root).as_posix())
    return orphans


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args(argv)
    orphans = find_orphans(args.root)
    if orphans:
        for orphan in orphans:
            print(f"orphan doc (no referrers): {orphan}", file=sys.stderr)
        return 1
    print("no orphan docs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
