#!/usr/bin/env python3
"""Every path the core file references must resolve.

Scans the always-loaded core (AGENTS.md) for backtick-quoted repo paths and
fails if any does not exist. A pointer to a missing file is a dangling
reference: the doc it names is gone or never existed.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# A backtick span that looks like a repo path: word chars, /, ., -, _ only.
PATH_RE = re.compile(r"`([A-Za-z0-9_][A-Za-z0-9_./-]*)`")
EXTS = (".md", ".py", ".yml", ".yaml", ".sh", ".toml", ".cfg", ".json")


def extract(content):
    """The path-like tokens referenced by the core, in order, deduplicated."""
    found, seen = [], set()
    for match in PATH_RE.finditer(content):
        token = match.group(1)
        if "/" in token or token.endswith(EXTS):
            if token not in seen:
                seen.add(token)
                found.append(token)
    return found


def check(content, root):
    """The referenced paths that do not exist under root."""
    root = Path(root)
    return [t for t in extract(content) if not (root / t).exists()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--core", default=str(ROOT / "AGENTS.md"))
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args(argv)
    content = Path(args.core).read_text(encoding="utf-8")
    missing = check(content, args.root)
    if missing:
        for token in missing:
            print(f"dangling pointer: {token}", file=sys.stderr)
        return 1
    print(f"pointers OK ({len(extract(content))} references)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
