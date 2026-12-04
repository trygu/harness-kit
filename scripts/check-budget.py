#!/usr/bin/env python3
"""The always-loaded core file stays under a line budget."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BUDGET = 150


def count_lines(path):
    return len(Path(path).read_text(encoding="utf-8").splitlines())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
    parser.add_argument("--core", default=str(ROOT / "AGENTS.md"))
    args = parser.parse_args(argv)
    n = count_lines(args.core)
    if n > args.budget:
        print(f"core file is {n} lines, over the budget of {args.budget}",
              file=sys.stderr)
        return 1
    print(f"core file {n} lines, budget {args.budget}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
