#!/usr/bin/env bash
# Validate the harness layout, run every checker, and list the slots to fill.
set -uo pipefail
cd "$(dirname "$0")"

echo "== Checkers =="
rc=0
python3 scripts/check-all.py || rc=$?

echo
echo "== Checker configuration =="
if [ -f harness.json ]; then
  echo "harness.json found; the checkers read it."
else
  echo "No harness.json: checkers use built-in defaults."
  echo "Copy templates/harness.json to the repo root to declare project facts."
fi

echo
echo "== Slots to fill =="
# Guidance only: scripts/check-fill.py (run above) is the enforcer, and it
# scans the core, never templates/, whose markers are part of the scaffold.
if grep -n "FILL" AGENTS.md 2>/dev/null; then
  echo
  echo "Fill section 5 of AGENTS.md, delete the markers, re-run ./init.sh."
else
  echo "No FILL markers left. The project map is filled in."
fi

exit $rc
