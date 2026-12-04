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

    def test_dir_entry_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "rb.md").write_text("**Status:** ok\n")
            self.assertEqual(check_status.main(["--runbook", tmp]), 0)

    def test_dir_entry_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "rb.md").write_text("no status\n")
            self.assertEqual(
                check_status.main(["--runbook", tmp, "--root", tmp]), 1)

    def test_file_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            rb = Path(tmp) / "rb.md"
            rb.write_text("**Status:** ok\n")
            self.assertEqual(
                check_status.main(["--runbook", str(rb), "--root", tmp]), 0)
            rb.write_text("no status\n")
            self.assertEqual(
                check_status.main(["--runbook", str(rb), "--root", tmp]), 1)

    def test_missing_declared_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                check_status.main(["--runbook", str(Path(tmp) / "nope.md")]),
                1)

    def test_missing_default_dir_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check_status.main(["--root", tmp]), 0)

    def test_config_runbooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rb.md").write_text("**Status:** ok\n")
            cfg = root / "harness.json"
            cfg.write_text('{"status": {"runbooks": ["rb.md"]}}')
            self.assertEqual(
                check_status.main(["--config", str(cfg), "--root", tmp]), 0)


if __name__ == "__main__":
    unittest.main()
