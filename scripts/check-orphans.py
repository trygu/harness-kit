#!/usr/bin/env python3
"""Live docs with zero referrers are stale.

Every markdown file matched by the scan globs must be referenced by at least
one other file in the repo. Entry-point docs (AGENTS.md, HARNESS.md,
README.md, ARCHIVE.md) are exempt.

The scan scope is a project fact: harness.json (orphans.scan) lists the
globs of live docs. "docs/*.md" keeps the check on top-level files while
subdirectories stay records; "rules/**/*.md" scans a directory recursively.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness_config

DEFAULT_SCAN = ("rules/**/*.md", "runbooks/**/*.md", "docs/**/*.md")
DEFAULT_EXEMPT = ("AGENTS.md", "HARNESS.md", "README.md", "ARCHIVE.md")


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


def find_orphans(root, scan=DEFAULT_SCAN, exempt=DEFAULT_EXEMPT):
    """Live docs matched by the scan globs with no referrers, as relative paths."""
    root = Path(root)
    orphans, seen = [], set()
    for pattern in scan:
        for doc in sorted(root.glob(pattern)):
            if not doc.is_file() or doc in seen:
                continue
            seen.add(doc)
            if doc.name in exempt:
                continue
            if referrer_count(doc, root) == 0:
                orphans.append(doc.relative_to(root).as_posix())
    return orphans


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--root", default=None)
    parser.add_argument("--scan", action="append", default=None,
                        help="glob of live docs (repeatable)")
    parser.add_argument("--exempt", action="append", default=None,
                        help="doc name exempt from the check (repeatable)")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.section(harness_config.load(args.config),
                                     "orphans")
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    root = args.root or str(ROOT)
    scan = tuple(args.scan) if args.scan \
        else tuple(cfg.get("scan", DEFAULT_SCAN))
    exempt = tuple(args.exempt) if args.exempt \
        else tuple(cfg.get("entry_points", DEFAULT_EXEMPT))
    orphans = find_orphans(root, scan, exempt)
    if orphans:
        for orphan in orphans:
            print(f"orphan doc (no referrers): {orphan}", file=sys.stderr)
        return 1
    print("no orphan docs")
    return 0


if __name__ == "__main__":
    sys.exit(main())