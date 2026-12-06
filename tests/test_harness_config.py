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
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "h.json"
            cfg.write_text('// a comment\n{"budget": {"lines": 5}}\n'
                           '// trailing\n')
            self.assertEqual(harness_config.load(str(cfg)),
                             {"budget": {"lines": 5}})

    def test_section(self):
        cfg = {"budget": {"lines": 5}, "orphans": None}
        self.assertEqual(harness_config.section(cfg, "budget"), {"lines": 5})
        self.assertEqual(harness_config.section(cfg, "orphans"), {})
        self.assertEqual(harness_config.section(cfg, "missing"), {})


class ResolveCoreTests(unittest.TestCase):
    def test_relative_core_anchors_to_root(self):
        got = harness_config.resolve_core(
            Path("/repo"), None, {"core": "docs/core.md"})
        self.assertEqual(got, Path("/repo/docs/core.md"))

    def test_default_core_is_agents_md(self):
        got = harness_config.resolve_core(Path("/repo"), None, {})
        self.assertEqual(got, Path("/repo/AGENTS.md"))

    def test_absolute_core_passes_through(self):
        got = harness_config.resolve_core(
            Path("/repo"), None, {"core": "/elsewhere/core.md"})
        self.assertEqual(got, Path("/elsewhere/core.md"))

    def test_explicit_core_wins(self):
        got = harness_config.resolve_core(
            Path("/repo"), "/cli/core.md", {"core": "AGENTS.md"})
        self.assertEqual(got, Path("/cli/core.md"))


if __name__ == "__main__":
    unittest.main()