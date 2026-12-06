#!/usr/bin/env python3
"""Product repos hold product code, never agent tooling.

The harness superproject keeps every AI artifact — instructions, skills,
MCP config — in its own tree. Each product declared in harness.json
(product.paths) is scanned in the working tree, and any banned name fails
the build: an uncommitted CLAUDE.md is still pollution, caught before the
commit. The declared exception is gitnexus: .gitnexus/ is a local,
gitignored index (runbooks/gitnexus.md) and is skipped by default.

Knobs, declared in harness.json (product section) or on the CLI:

- paths: product directories to scan (--product, repeatable, overrides).
  Absent or empty, the check skips: no product boundary, nothing to scan.
  A declared path that is missing — or an empty directory, the shape of
  an uninitialized submodule — fails.
- forbidden: replaces the default deny-list of agent-artifact names; a
  name bans files and directories alike, matched exactly — case matters.
- allow: deny-list matches tolerated here; a directory entry tolerates
  its whole subtree. Exceptions are written down, not silent.
- skip_dirs: directories never descended into (VCS, caches, build
  output, .gitnexus). Symlinks are never followed.
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness_config

# Agent-tool locations: instruction files and tool config directories.
# Toolchain differences are a `forbidden` override away.
DEFAULT_FORBIDDEN = frozenset({
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", ".mcp.json", "opencode.json",
    "opencode.jsonc", ".cursorrules", ".windsurfrules", ".clinerules",
    "copilot-instructions.md",
    ".agents", ".claude", ".codex", ".cursor", ".gemini", ".opencode",
})
# Generated and local state the scan never descends into; .gitnexus is
# the declared gitnexus exception.
DEFAULT_SKIP_DIRS = frozenset({
    ".git", ".gitnexus", ".venv", "__pycache__", "build", "dist",
    "node_modules", "out", "target", "venv",
})


def scan(product, forbidden=DEFAULT_FORBIDDEN, skip=DEFAULT_SKIP_DIRS,
         allow=()):
    """Banned names present under product, as product-relative paths."""
    product = Path(product)
    allow = {Path(a) for a in allow}
    hits = []
    for dirpath, dirnames, filenames in os.walk(product):
        here = Path(dirpath)
        keep = []
        for name in sorted(dirnames):
            rel = (here / name).relative_to(product)
            if name in skip or rel in allow:
                continue
            if name in forbidden:
                hits.append(rel)  # banned subtree: reported once, not entered
                continue
            keep.append(name)
        dirnames[:] = keep
        for name in sorted(filenames):
            rel = (here / name).relative_to(product)
            if name in forbidden and rel not in allow:
                hits.append(rel)
    return sorted(hits, key=str)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--root", default=None,
                        help="repo root that product paths resolve against")
    parser.add_argument("--product", action="append", default=None,
                        help="product directory to scan (repeatable; "
                             "overrides the config)")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.section(harness_config.load(args.config),
                                     "product")
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    root = Path(args.root) if args.root else ROOT
    paths = args.product if args.product else cfg.get("paths", [])
    if not paths:
        print("no products declared; nothing to scan")
        return 0
    if not isinstance(paths, list):
        print("product.paths must be a list of directories", file=sys.stderr)
        return 1
    forbidden = frozenset(cfg.get("forbidden", DEFAULT_FORBIDDEN))
    skip = frozenset(cfg.get("skip_dirs", DEFAULT_SKIP_DIRS))
    allow = tuple(Path(a) for a in cfg.get("allow", []))
    rc = 0
    for entry in paths:
        product = Path(entry)
        if not product.is_absolute():
            product = root / product
        if product == root or product == Path(product.anchor):
            print(f"refusing to scan {entry}: resolves to a root, not a "
                  "product subdirectory", file=sys.stderr)
            rc = 1
            continue
        if not product.is_dir():
            print(f"declared product not found: {entry}", file=sys.stderr)
            rc = 1
            continue
        if not any(product.iterdir()):
            print(f"declared product is an empty directory "
                  f"(uninitialized submodule?): {entry}", file=sys.stderr)
            rc = 1
            continue
        for rel in scan(product, forbidden, skip, allow):
            print(f"product artifact: {entry}/{rel}", file=sys.stderr)
            rc = 1
    if rc == 0:
        print(f"{len(paths)} product repos clean")
    return rc


if __name__ == "__main__":
    sys.exit(main())