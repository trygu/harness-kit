import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_status", SCRIPTS / "check-status.py")
check_status = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_status)


class StatusTests(unittest.TestCase):
    def test_status_present(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("# Runbook\n\n**Status:** current.\n")
            path = f.name
        self.assertFalse(check_status.missing_status(path))

    def test_status_missing(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("# Runbook\n\nNo status here.\n")
            path = f.name
        self.assertTrue(check_status.missing_status(path))

    def test_dir_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "rb.md").write_text("**Status:** ok\n")
            self.assertEqual(check_status.main(["--dir", tmp]), 0)

    def test_dir_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "rb.md").write_text("no status\n")
            self.assertEqual(check_status.main(["--dir", tmp]), 1)


if __name__ == "__main__":
    unittest.main()
