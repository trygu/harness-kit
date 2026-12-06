#!/usr/bin/env python3
"""Run every harness checker; fail if any does.

Single entry point for CI and init.sh. Each checker is a module in this
directory with a main() returning an exit code. archive-index can mutate, so it
runs in --check mode here.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (module file, args) for each checker, in run order.
CHECKERS = [
    ("check-budget", []),
    ("check-fill", []),
    ("check-pointers", []),
    ("check-orphans", []),
    ("check-status", []),
    ("check-tdd", []),
    ("check-product", []),
    ("check-roles", []),
    ("check-commits", []),
    ("archive-index", ["--check"]),
]


def load(name):
    spec = importlib.util.spec_from_file_location(
        name.replace("-", "_"), HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None):
    failed = []
    for name, args in CHECKERS:
        if load(name).main(args) != 0:
            failed.append(name)
    if failed:
        print("failed: " + ", ".join(failed), file=sys.stderr)
        return 1
    print("all checkers pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
