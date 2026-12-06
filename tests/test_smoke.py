"""The harness must work for a real user: init.sh, from a fresh copy.

CI runs every checker from the repo it was written in — the builder's
view. This suite is the user's view: copy the scaffold the way a new
adopter receives it, run its entry point, and check the verdict. It is a
test and not a checker on purpose: a checker here would run init.sh,
which runs check-all, which would run the checker again.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
IGNORE = shutil.ignore_patterns(".git", "__pycache__", "*.pyc",
                                ".venv", "out", ".DS_Store")


def fresh_copy(tmp):
    """The scaffold as a new adopter receives it."""
    dest = Path(tmp) / "project"
    shutil.copytree(REPO, dest, ignore=IGNORE)
    return dest


def run_init(dest):
    return subprocess.run([str(dest / "init.sh")],
                          capture_output=True, text=True, timeout=120)


class SmokeTests(unittest.TestCase):
    def test_init_sh_succeeds_from_a_fresh_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_init(fresh_copy(tmp))
            self.assertEqual(result.returncode, 0,
                             result.stdout + result.stderr)
            self.assertIn("all checkers pass", result.stdout)
            self.assertIn("No FILL markers left", result.stdout)

    def test_init_sh_fails_when_a_slot_marker_is_left_behind(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = fresh_copy(tmp)
            agents = dest / "AGENTS.md"
            agents.write_text(agents.read_text()
                              + "\n<!-- FILL: leftover -->\n")
            result = run_init(dest)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("check-fill", result.stderr)


if __name__ == "__main__":
    unittest.main()