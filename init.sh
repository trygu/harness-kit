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
if grep -rn "FILL" AGENTS.md templates/ 2>/dev/null; then
  echo
  echo "Fill the FILL markers above, then re-run ./init.sh."
else
  echo "No FILL markers left. The project map is filled in."
fi

exit $rc
