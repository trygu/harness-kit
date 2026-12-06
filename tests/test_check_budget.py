import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_budget", SCRIPTS / "check-budget.py")
check_budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_budget)


class BudgetTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.n = 0

    def write(self, n):
        self.n += 1
        path = self.tmp / f"core-{self.n}.md"
        path.write_text("\n".join(["line"] * n))
        return str(path)

    def test_under_budget_passes(self):
        self.assertEqual(check_budget.main(["--core", self.write(10), "--budget", "20"]), 0)

    def test_over_budget_fails(self):
        self.assertEqual(check_budget.main(["--core", self.write(30), "--budget", "20"]), 1)

    def test_count_lines(self):
        self.assertEqual(check_budget.count_lines(self.write(5)), 5)

    def test_exclude_blocks_strips_generated_section(self):
        path = self.tmp / "gen.md"
        path.write_text("a\nb\n<!-- gen:start -->\n"
                        "x\ny\nz\n<!-- gen:end -->\nc\n")
        blocks = [("<!-- gen:start -->", "<!-- gen:end -->")]
        self.assertEqual(check_budget.count_lines(str(path)), 8)
        self.assertEqual(check_budget.count_lines(str(path), blocks), 4)

    def test_config_drives_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            core = Path(tmp) / "core.md"
            core.write_text("\n".join(["l"] * 10))
            cfg = Path(tmp) / "harness.json"
            cfg.write_text('{"budget": {"lines": 5}}')
            self.assertEqual(
                check_budget.main(["--config", str(cfg),
                                   "--core", str(core)]), 1)
            cfg.write_text('{"budget": {"lines": 20}}')
            self.assertEqual(
                check_budget.main(["--config", str(cfg),
                                   "--core", str(core)]), 0)

    def test_cli_overrides_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            core = Path(tmp) / "core.md"
            core.write_text("\n".join(["l"] * 10))
            cfg = Path(tmp) / "harness.json"
            cfg.write_text('{"budget": {"lines": 5}}')
            self.assertEqual(
                check_budget.main(["--config", str(cfg), "--core", str(core),
                                   "--budget", "20"]), 0)

    def test_relative_core_resolves_against_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "core.md").write_text("\n".join(["l"] * 10))
            cfg = root / "harness.json"
            cfg.write_text('{"budget": {"core": "docs/core.md", "lines": 20}}')
            self.assertEqual(
                check_budget.main(["--config", str(cfg), "--root", str(root)]),
                0)

    def test_missing_config_file_fails(self):
        self.assertEqual(
            check_budget.main(["--config", "/nonexistent/harness.json"]), 1)

    def test_missing_core_fails_with_clear_message(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = check_budget.main(["--core", "/nonexistent/core.md"])
        self.assertEqual(rc, 1)
        self.assertIn("core file not found", err.getvalue())


if __name__ == "__main__":
    unittest.main()
