import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "harness_config", SCRIPTS / "harness_config.py")
harness_config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness_config)


class ConfigTests(unittest.TestCase):
    def test_absent_default_is_empty(self):
        original = harness_config.ROOT
        with tempfile.TemporaryDirectory() as tmp:
            harness_config.ROOT = Path(tmp)
            try:
                self.assertEqual(harness_config.load(None), {})
            finally:
                harness_config.ROOT = original

    def test_explicit_missing_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                harness_config.load(str(Path(tmp) / "nope.json"))

    def test_parses_json_and_strips_comments(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json",
                                         delete=False) as f:
            f.write('// a comment\n{"budget": {"lines": 5}}\n// trailing\n')
            path = f.name
        self.assertEqual(harness_config.load(path),
                         {"budget": {"lines": 5}})

    def test_section(self):
        cfg = {"budget": {"lines": 5}, "orphans": None}
        self.assertEqual(harness_config.section(cfg, "budget"), {"lines": 5})
        self.assertEqual(harness_config.section(cfg, "orphans"), {})
        self.assertEqual(harness_config.section(cfg, "missing"), {})


if __name__ == "__main__":
    unittest.main()