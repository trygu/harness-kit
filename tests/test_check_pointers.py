import contextlib
import importlib.util
import io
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

    def test_extension_match_ignores_slash_tokens(self):
        content = "Branch `docs/java-history-reference` lives in " \
                  "`rules/a.md`.\n"
        self.assertEqual(check_pointers.extract(content, match="extension"),
                         ["rules/a.md"])
        self.assertIn("docs/java-history-reference",
                      check_pointers.extract(content))

    def test_skip_prefix_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            content = "See `repos/external/docs/tui.md`.\n"
            self.assertEqual(check_pointers.check(content, tmp),
                             ["repos/external/docs/tui.md"])
            self.assertEqual(
                check_pointers.check(content, tmp, skip=("repos/",)), [])

    def test_config_drives_match_and_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            core = root / "core.md"
            core.write_text("Branch `docs/java-history-reference` and "
                            "`repos/ext/docs/tui.md`.\n")
            cfg = root / "harness.json"
            cfg.write_text('{"pointers": {"match": "extension", '
                           '"skip_prefixes": ["repos/"]}}')
            self.assertEqual(
                check_pointers.main(["--config", str(cfg),
                                     "--core", str(core), "--root", tmp]), 0)

    def test_relative_core_resolves_against_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "core.md").write_text("See `init.sh`.\n")
            (root / "init.sh").write_text("x")
            cfg = root / "harness.json"
            cfg.write_text('{"pointers": {"core": "docs/core.md"}}')
            self.assertEqual(
                check_pointers.main(["--config", str(cfg), "--root", tmp]), 0)

    def test_missing_core_fails_with_clear_message(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = check_pointers.main(["--core", "/nonexistent/core.md"])
        self.assertEqual(rc, 1)
        self.assertIn("core file not found", err.getvalue())


if __name__ == "__main__":
    unittest.main()
