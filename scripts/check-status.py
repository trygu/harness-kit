#!/usr/bin/env python3
"""Operational runbooks carry a status line.

A reader must tell at a glance whether a runbook is current, parked, or
superseded, so each one carries a **Status:** line. Which files are runbooks
is a project fact: harness.json (status.runbooks) lists them, each entry a
file or a directory scanned recursively. With no declaration the runbooks/
directory is used when it exists.

An entry declared in harness.json or on the CLI that does not exist is an
error: a declared runbook that vanished is drift, not a default.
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

DEFAULT_RUNBOOKS = ("runbooks",)
STATUS_RE = re.compile(r"^\*\*Status:\*\*|^Status:", re.MULTILINE)


def missing_status(path):
    """True when the file has no status line."""
    return not STATUS_RE.search(Path(path).read_text(encoding="utf-8"))


def display(doc, root):
    """The doc path as relative to root, absolute when outside it."""
    try:
        return doc.relative_to(root).as_posix()
    except ValueError:
        return doc.as_posix()


def collect(entries, root, required=True):
    """(runbook files, declared entries that do not exist).

    A directory contributes its markdown files recursively. A missing
    directory is skipped unless required; a missing file always counts as
    missing.
    """
    root = Path(root)
    docs, missing = [], []
    for entry in entries:
        path = root / entry
        if path.is_dir():
            docs.extend(sorted(path.rglob("*.md")))
        elif path.is_file():
            docs.append(path)
        elif entry == DEFAULT_RUNBOOKS[0] and not required:
            continue
        else:
            missing.append(entry)
    return docs, missing


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--root", default=None)
    parser.add_argument("--runbook", action="append", default=None,
                        help="runbook file or directory (repeatable)")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.section(harness_config.load(args.config), "status")
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    root = Path(args.root or ROOT)
    declared = bool(args.runbook) or "runbooks" in cfg
    entries = (tuple(args.runbook) if args.runbook
               else tuple(cfg.get("runbooks", DEFAULT_RUNBOOKS)))
    docs, missing = collect(entries, root, required=declared)
    if missing:
        for entry in missing:
            print(f"declared runbook not found: {entry}", file=sys.stderr)
        return 1
    bad = [doc for doc in docs if missing_status(doc)]
    if bad:
        for doc in bad:
            print(f"runbook without a status line: "
                  f"{display(doc, root)}", file=sys.stderr)
        return 1
    print(f"{len(docs)} runbooks carry status lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())