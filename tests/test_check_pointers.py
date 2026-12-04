import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_pointers", SCRIPTS / "check-pointers.py")
check_pointers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_pointers)


class PointerTests(unittest.TestCase):
    def test_existing_paths_resolve(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rules").mkdir()
            (root / "rules" / "lifecycle.md").write_text("x")
            (root / "init.sh").write_text("x")
            content = "See `rules/lifecycle.md` and `init.sh`.\n"
            self.assertEqual(check_pointers.check(content, root), [])

    def test_dangling_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            content = "See `rules/missing.md`.\n"
            self.assertEqual(check_pointers.check(content, tmp), ["rules/missing.md"])

    def test_non_paths_ignored(self):
        content = "Use `FILL` and `YYYY-MM-DD` and `a b` and `s3://bucket`.\n"
        self.assertEqual(check_pointers.extract(content), [])


if __name__ == "__main__":
    unittest.main()
