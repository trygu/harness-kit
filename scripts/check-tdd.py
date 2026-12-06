#!/usr/bin/env python3
"""Every checker ships with a test.

The mechanical floor of the TDD rule: a checker without a test is a rule
with extra steps. Every scripts/check*.py must have a matching
tests/test_<name with hyphens as underscores>.py — any name shaped like a
checker is held to the same floor. The runner, check-all, is exempt: it
aggregates the others and its pipeline is exercised by
tests/test_dogfood.py.

Name pairing is the contract this check enforces; whether a test is any
good — failing fixtures included — is review's job, per rules/tdd.md.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# check-all aggregates the other checkers; it is the runner, not a checker.
EXEMPT = {"check-all"}


def untested(scripts_dir, tests_dir):
    """Checker scripts with no matching test file, in order."""
    missing = []
    for script in sorted(scripts_dir.glob("check*.py")):
        if script.stem in EXEMPT:
            continue
        expected = tests_dir / ("test_" + script.stem.replace("-", "_") + ".py")
        if not expected.is_file():
            missing.append(script)
    return missing


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=None)
    args = parser.parse_args(argv)
    root = Path(args.root) if args.root else ROOT
    scripts_dir, tests_dir = root / "scripts", root / "tests"
    if not scripts_dir.is_dir():
        print("no scripts/ directory; nothing to check")
        return 0
    checkers = [s for s in sorted(scripts_dir.glob("check*.py"))
                if s.stem not in EXEMPT]
    missing = untested(scripts_dir, tests_dir)
    if missing:
        for script in missing:
            expected = "test_" + script.stem.replace("-", "_") + ".py"
            print(f"untested checker: {script.relative_to(root)} "
                  f"(expected tests/{expected})", file=sys.stderr)
        return 1
    print(f"{len(checkers)} checkers, all tested")
    return 0


if __name__ == "__main__":
    sys.exit(main())