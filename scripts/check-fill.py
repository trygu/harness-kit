#!/usr/bin/env python3
"""Slot markers are deleted from the core once the slot is filled.

The scaffold ships FILL markers (HTML comments) showing where a project
declares its own facts. A marker left behind is a slot the project never
claimed: init.sh guidance pointing at it becomes noise, and the core keeps
scaffolding prose that is not the project's. Prose mentions of FILL are
documentation, not slots, so only comment content counts.

Project knobs, declared in harness.json (fill section) or on the CLI:

- core: the file scanned for leftover markers; a config value resolves
  against the repo root (default AGENTS.md).
- placeholders: also flag ALL-CAPS angle-bracket tokens
  (<PROJECT-NAME>) as leftover scaffolding. Off by default: prose may
  legitimately show examples like <YOUR-KEY>.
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

COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)
PLACEHOLDER_RE = re.compile(r"<[A-Z][A-Z0-9]*(?:[-_][A-Z0-9]+)*>")


def fill_markers(content):
    """1-based line numbers of HTML comments containing the FILL token."""
    lines = []
    for m in COMMENT_RE.finditer(content):
        if re.search(r"\bFILL\b", m.group(1)):
            lines.append(content.count("\n", 0, m.start()) + 1)
    return lines


def placeholder_tokens(content):
    """(1-based line, token) for each ALL-CAPS angle-bracket placeholder."""
    return [(content.count("\n", 0, m.start()) + 1, m.group(0))
            for m in PLACEHOLDER_RE.finditer(content)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--core", default=None)
    parser.add_argument("--root", default=None,
                        help="repo root the core path resolves against")
    parser.add_argument("--placeholders", action="store_true", default=None,
                        help="also flag ALL-CAPS <PLACEHOLDER> tokens")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.section(harness_config.load(args.config), "fill")
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    core = harness_config.resolve_core(args.root or ROOT, args.core, cfg)
    want_placeholders = (args.placeholders
                         if args.placeholders is not None
                         else bool(cfg.get("placeholders", False)))
    try:
        content = Path(core).read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"core file not found: {core}", file=sys.stderr)
        return 1
    markers = fill_markers(content)
    tokens = placeholder_tokens(content) if want_placeholders else []
    name = Path(core).name
    for line in markers:
        print(f"{name}:{line}: FILL marker not removed", file=sys.stderr)
    for line, token in tokens:
        print(f"{name}:{line}: leftover placeholder {token}", file=sys.stderr)
    if markers or tokens:
        return 1
    what = ("FILL markers or placeholders" if want_placeholders
            else "FILL markers")
    print(f"no {what} in {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())