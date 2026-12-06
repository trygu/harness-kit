import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_fill", SCRIPTS / "check-fill.py")
check_fill = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_fill)


class FillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.n = 0

    def write(self, content):
        self.n += 1
        path = self.tmp / f"core-{self.n}.md"
        path.write_text(content)
        return str(path)

    def test_clean_core_passes(self):
        self.assertEqual(check_fill.main(["--core", self.write("# Core\n")]), 0)

    def test_marker_fails(self):
        path = self.write("a\n<!-- FILL: declare your facts.\nmore -->\nb\n")
        self.assertEqual(check_fill.main(["--core", path]), 1)

    def test_fill_markers_reports_line_of_comment_start(self):
        content = "a\n<!-- FILL: x\ncontinued -->\nc\n"
        self.assertEqual(check_fill.fill_markers(content), [2])

    def test_prose_mention_ignored(self):
        path = self.write("Delete the `FILL` markers, but never write one.\n")
        self.assertEqual(check_fill.main(["--core", path]), 0)

    def test_comment_without_fill_ignored(self):
        path = self.write("<!-- a generated block, not a slot -->\n")
        self.assertEqual(check_fill.main(["--core", path]), 0)

    def test_filling_comment_passes(self):
        path = self.write("<!-- FILLING: not a slot -->\n")
        self.assertEqual(check_fill.main(["--core", path]), 0)

    def test_word_boundary_matches_only_the_token(self):
        self.assertEqual(check_fill.fill_markers("<!-- FILLING -->\n"), [])
        self.assertEqual(check_fill.fill_markers("<!-- REFILL -->\n"), [])
        self.assertEqual(check_fill.fill_markers("<!-- FILL: x -->\n"), [1])

    def test_config_drives_core(self):
        with tempfile.TemporaryDirectory() as tmp:
            core = Path(tmp) / "core.md"
            core.write_text("<!-- FILL: x -->\n")
            cfg = Path(tmp) / "harness.json"
            cfg.write_text(json.dumps({"fill": {"core": str(core)}}))
            self.assertEqual(check_fill.main(["--config", str(cfg)]), 1)

    def test_cli_overrides_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            core = Path(tmp) / "core.md"
            core.write_text("<!-- FILL: x -->\n")
            cfg = Path(tmp) / "harness.json"
            cfg.write_text(json.dumps({"fill": {"core": str(core)}}))
            clean = Path(tmp) / "clean.md"
            clean.write_text("# Core\n")
            self.assertEqual(
                check_fill.main(["--config", str(cfg), "--core", str(clean)]), 0)

    def test_relative_core_resolves_against_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "core.md").write_text("# clean\n")
            cfg = root / "harness.json"
            cfg.write_text(json.dumps({"fill": {"core": "docs/core.md"}}))
            self.assertEqual(
                check_fill.main(["--config", str(cfg), "--root", str(root)]), 0)

    def test_missing_config_file_fails(self):
        self.assertEqual(check_fill.main(["--config", "/nonexistent/harness.json"]), 1)

    def test_missing_core_fails_with_clear_message(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = check_fill.main(["--core", "/nonexistent/core.md"])
        self.assertEqual(rc, 1)
        self.assertIn("core file not found", err.getvalue())

    def test_placeholders_off_by_default(self):
        path = self.write("Use <PROJECT-NAME> as the placeholder.\n")
        self.assertEqual(check_fill.main(["--core", path]), 0)

    def test_placeholders_config_enables_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            core = Path(tmp) / "core.md"
            core.write_text("Configure <PROJECT-NAME> and <API-KEY>.\n")
            cfg = Path(tmp) / "harness.json"
            cfg.write_text(json.dumps({"fill": {"core": str(core),
                                                "placeholders": True}}))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = check_fill.main(["--config", str(cfg)])
            self.assertEqual(rc, 1)
            self.assertIn("PROJECT-NAME", err.getvalue())
            self.assertIn("API-KEY", err.getvalue())

    def test_placeholders_cli_flag(self):
        path = self.write("Set <YOUR-TOKEN> here.\n")
        self.assertEqual(
            check_fill.main(["--core", path, "--placeholders"]), 1)

    def test_lowercase_angle_brackets_never_flagged(self):
        path = self.write("Run `git checkout <branch>` for <your-name>.\n")
        self.assertEqual(
            check_fill.main(["--core", path, "--placeholders"]), 0)

    def test_placeholder_tokens_reports_lines(self):
        got = check_fill.placeholder_tokens("a\nuse <FOO-BAR> here\n")
        self.assertEqual(got, [(2, "<FOO-BAR>")])


if __name__ == "__main__":
    unittest.main()