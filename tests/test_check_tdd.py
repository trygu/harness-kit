import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_tdd", SCRIPTS / "check-tdd.py")
check_tdd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_tdd)


class TddTests(unittest.TestCase):
    def repo(self, tmp, scripts=(), tests=()):
        root = Path(tmp)
        (root / "scripts").mkdir(exist_ok=True)
        (root / "tests").mkdir(exist_ok=True)
        for name in scripts:
            (root / "scripts" / name).write_text("x")
        for name in tests:
            (root / "tests" / name).write_text("x")
        return str(root)

    def test_paired_checker_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, ["check-foo.py"], ["test_check_foo.py"])
            self.assertEqual(check_tdd.main(["--root", tmp]), 0)

    def test_untested_checker_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, ["check-bar.py"], [])
            self.assertEqual(check_tdd.main(["--root", tmp]), 1)

    def test_runner_is_exempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, ["check-all.py"], [])
            self.assertEqual(check_tdd.main(["--root", tmp]), 0)

    def test_hyphens_map_to_underscores(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, ["check-foo-bar.py"],
                     ["test_check_foo_bar.py"])
            self.assertEqual(check_tdd.main(["--root", tmp]), 0)

    def test_underscore_name_is_held_to_the_floor(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, ["check_foo.py"], [])
            self.assertEqual(check_tdd.main(["--root", tmp]), 1)

    def test_missing_tests_dir_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "check-foo.py").write_text("x")
            self.assertEqual(check_tdd.main(["--root", tmp]), 1)

    def test_no_scripts_dir_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check_tdd.main(["--root", tmp]), 0)


if __name__ == "__main__":
    unittest.main()