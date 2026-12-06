#!/usr/bin/env python3
"""Every in-tree path the core file references must resolve.

Scans the always-loaded core (AGENTS.md) for backtick-quoted repo paths and
fails if any does not exist. A pointer to a missing file is a dangling
reference: the doc it names is gone or never existed.

Two project knobs, declared in harness.json (pointers section) or on the CLI:

- match: "path" (default) checks tokens containing a slash or a known
  extension; "extension" checks extension-bearing tokens only, so branch
  names and bare directory mentions are not mistaken for files.
- skip_prefixes: tokens under these prefixes are ignored, for paths the repo
  does not own, such as external checkouts.
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness_config

# A backtick span that looks like a repo path: word chars, /, ., -, _ only.
PATH_RE = re.compile(r"`([A-Za-z0-9_][A-Za-z0-9_./-]*)`")
EXTS = (".md", ".py", ".yml", ".yaml", ".sh", ".toml", ".cfg", ".json")


def extract(content, match="path"):
    """The path-like tokens referenced by the core, in order, deduplicated."""
    found, seen = [], set()
    for token in (m.group(1) for m in PATH_RE.finditer(content)):
        hit = token.endswith(EXTS) if match == "extension" \
            else "/" in token or token.endswith(EXTS)
        if hit and token not in seen:
            seen.add(token)
            found.append(token)
    return found


def check(content, root, skip=(), match="path"):
    """The referenced paths that do not exist under root."""
    root = Path(root)
    return [t for t in extract(content, match)
            if not any(t.startswith(p) for p in skip)
            and not (root / t).exists()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--core", default=None)
    parser.add_argument("--root", default=None)
    parser.add_argument("--match", choices=("path", "extension"), default=None)
    parser.add_argument("--skip", action="append", default=None,
                        help="path prefix to ignore (repeatable)")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.section(harness_config.load(args.config),
                                     "pointers")
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    core = args.core or str(ROOT / cfg.get("core", "AGENTS.md"))
    root = args.root or str(ROOT)
    match = args.match or cfg.get("match", "path")
    skip = (tuple(args.skip) if args.skip
            else tuple(cfg.get("skip_prefixes", [])))
    try:
        content = Path(core).read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"core file not found: {core}", file=sys.stderr)
        return 1
    missing = check(content, root, skip, match)
    if missing:
        for token in missing:
            print(f"dangling pointer: {token}", file=sys.stderr)
        return 1
    print(f"pointers OK ({len(extract(content, match))} references, skipped "
          f"{', '.join(skip) or 'none'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())