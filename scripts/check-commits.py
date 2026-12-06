#!/usr/bin/env python3
"""Every commit subject is a conventional commit.

History is read by everyone who arrives later — a bisect, a scan, a
changelog generator. The conventional-commits subject format
(`type(optional scope)!: subject`, type from the fixed vocabulary)
makes each commit's intent parseable at a glance. This checker
enforces it: by default HEAD only — the commit about to be made —
and `--range SPEC` audits a whole history (`--range --all`).

Git-generated merge subjects ("Merge branch ...", "Merge pull
request ...") are exempt: git writes them, nobody chose them.

Not a git repo, or no commits yet: nothing to check, pass.
"""
import re
import subprocess
import sys
from pathlib import Path

TYPES = ("feat", "fix", "docs", "style", "refactor", "perf",
         "test", "build", "ci", "chore", "revert")
# Scope excludes spaces and "!" so "feat(scope with space)" and
# "feat(x!)" are refused; the breaking marker goes after the scope.
SUBJECT_RE = re.compile(
    r"^(?:" + "|".join(TYPES) + r")(?:\([a-zA-Z0-9._/-]+\))?!?: .+$")
MERGE_RE = re.compile(r"^Merge\s")


def is_conventional(subject):
    """True when the subject follows the conventional-commits format."""
    return bool(SUBJECT_RE.match(subject))


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True)


def parse_args(argv):
    """(--root, --range) or None on an unknown argument.

    Parsed by hand: argparse refuses values that start with "-" and
    "--range --all" is the idiomatic spelling.
    """
    root, rev = None, None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--root" and i + 1 < len(argv):
            root, i = argv[i + 1], i + 2
        elif arg.startswith("--root="):
            root, i = arg.split("=", 1)[1], i + 1
        elif arg == "--range" and i + 1 < len(argv):
            rev, i = argv[i + 1], i + 2
        elif arg.startswith("--range="):
            rev, i = arg.split("=", 1)[1], i + 1
        else:
            return None, None, arg
    return root, rev, None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root, rev, bad_arg = parse_args(argv)
    if bad_arg is not None:
        print(f"check-commits: unknown argument: {bad_arg}",
              file=sys.stderr)
        return 2
    root = Path(root) if root else Path(__file__).resolve().parent.parent
    if git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        print("check-commits: not a git repo, nothing to check")
        return 0
    log = (git(root, "log", "--format=%h %s", rev) if rev
           else git(root, "log", "-1", "--format=%h %s"))
    if log.returncode != 0:
        if rev:
            print(f"check-commits: cannot read {rev}: "
                  f"{log.stderr.strip()}", file=sys.stderr)
            return 1
        print("check-commits: no commits yet, nothing to check")
        return 0
    lines = [line for line in log.stdout.splitlines() if line.strip()]
    subjects = [line.split(" ", 1)[1] if " " in line else ""
                for line in lines]
    bad = [line for line, subject in zip(lines, subjects)
           if not MERGE_RE.match(subject)
           and not is_conventional(subject)]
    if bad:
        for line in bad:
            print(f"non-conventional commit: {line}", file=sys.stderr)
        return 1
    checked = len([s for s in subjects if not MERGE_RE.match(s)])
    merges = len(lines) - checked
    print(f"{checked} commit{'s' if checked != 1 else ''} conventional"
          f" ({rev or 'HEAD'}), "
          f"{merges} merge{'s' if merges != 1 else ''} exempt")
    return 0


if __name__ == "__main__":
    sys.exit(main())