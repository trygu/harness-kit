#!/usr/bin/env python3
"""Live docs unreachable from the entry points are stale.

Every markdown file matched by the scan globs must be reachable from the
entry-point docs (AGENTS.md, HARNESS.md, README.md, ARCHIVE.md), directly
or through other docs. A referrer count is not enough: two abandoned docs
that cite each other each look "referenced" while the core never reaches
them. Reachability from the core catches that.

The scan scope is a project fact: harness.json (orphans.scan) lists the
globs of live docs. "docs/*.md" keeps the check on top-level files while
subdirectories stay records; "rules/**/*.md" scans a directory recursively.
"""
import argparse
from collections import deque
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness_config

DEFAULT_SCAN = ("rules/**/*.md", "runbooks/**/*.md", "docs/**/*.md")
DEFAULT_EXEMPT = ("AGENTS.md", "HARNESS.md", "README.md", "ARCHIVE.md")


def _md_texts(root):
    """Every .md file under root, mapped to its text (empty on read error)."""
    texts = {}
    for path in Path(root).rglob("*.md"):
        if ".git" in path.parts:
            continue
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            texts[path] = ""
    return texts


def find_orphans(root, scan=DEFAULT_SCAN, exempt=DEFAULT_EXEMPT):
    """Live docs not reachable from the entry points, as relative paths.

    Reachability, not referrer count: a doc is live only if the entry
    points lead to it, directly or through other docs. Breadth-first from
    the entry-point docs that exist; anything the scan matched but never
    reached is an orphan. Two abandoned docs that cite each other each
    have a "referrer" yet are still orphans — the core never reaches them.
    """
    root = Path(root)
    texts = _md_texts(root)
    all_md = list(texts)
    rel = {path: path.relative_to(root).as_posix() for path in all_md}

    def mentions(src, dst):
        text = texts[src]
        return dst.name in text or rel[dst] in text

    # Candidate docs: the scan globs, minus the entry-point names.
    scanned, seen = [], set()
    for pattern in scan:
        for doc in sorted(root.glob(pattern)):
            if not doc.is_file() or doc in seen:
                continue
            seen.add(doc)
            if doc.name not in exempt:
                scanned.append(doc)

    # Breadth-first from the entry-point docs that exist.
    roots = [path for path in all_md if path.name in exempt]
    reached = set(roots)
    queue = deque(roots)
    while queue:
        current = queue.popleft()
        for target in all_md:
            if target not in reached and mentions(current, target):
                reached.add(target)
                queue.append(target)
    return [doc.relative_to(root).as_posix() for doc in scanned
            if doc not in reached]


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