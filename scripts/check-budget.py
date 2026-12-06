#!/usr/bin/env python3
"""The always-loaded core file stays under a line budget.

Machine-generated sections between declared marker pairs are excluded from
the count: the budget constrains what the project writes, not what a
generator emits. Declare the marker pairs in harness.json
(budget.exclude_blocks) or with --exclude-block.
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

DEFAULT_BUDGET = 150


def strip_blocks(text, blocks):
    """Remove each (start, end) marker pair, markers included."""
    for start, end in blocks:
        pattern = re.escape(start) + ".*?" + re.escape(end)
        text = re.sub(pattern, "", text, flags=re.DOTALL)
    return text


def count_lines(path, blocks=()):
    """Line count of the file with the excluded blocks removed."""
    text = Path(path).read_text(encoding="utf-8")
    return len(strip_blocks(text, blocks).splitlines())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--core", default=None)
    parser.add_argument("--root", default=None,
                        help="repo root the core path resolves against")
    parser.add_argument("--budget", type=int, default=None)
    parser.add_argument("--exclude-block", nargs=2, action="append",
                        default=None, metavar=("START", "END"),
                        help="marker pair whose block is excluded "
                             "(repeatable)")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.section(harness_config.load(args.config), "budget")
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    core = harness_config.resolve_core(args.root or ROOT, args.core, cfg)
    budget = (args.budget if args.budget is not None
              else int(cfg.get("lines", DEFAULT_BUDGET)))
    blocks = (tuple(map(tuple, args.exclude_block)) if args.exclude_block
              else tuple(tuple(pair) for pair in cfg.get("exclude_blocks", [])))
    try:
        total = count_lines(core, ())
        written = count_lines(core, blocks) if blocks else total
    except FileNotFoundError:
        print(f"core file not found: {core}", file=sys.stderr)
        return 1
    if written > budget:
        print(f"core file is {written} lines, over the budget of {budget}",
              file=sys.stderr)
        return 1
    excluded = total - written
    if excluded:
        print(f"core file {written} lines written (+ {excluded} in excluded "
              f"generated blocks, {total} loaded), budget {budget}")
    else:
        print(f"core file {written} lines, budget {budget}")
    return 0


if __name__ == "__main__":
    sys.exit(main())