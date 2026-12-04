import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_budget", SCRIPTS / "check-budget.py")
check_budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_budget)


class BudgetTests(unittest.TestCase):
    def write(self, n):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        f.write("\n".join(["line"] * n))
        f.close()
        return f.name

    def test_under_budget_passes(self):
        self.assertEqual(check_budget.main(["--core", self.write(10), "--budget", "20"]), 0)

    def test_over_budget_fails(self):
        self.assertEqual(check_budget.main(["--core", self.write(30), "--budget", "20"]), 1)

    def test_count_lines(self):
        self.assertEqual(check_budget.count_lines(self.write(5)), 5)

    def test_exclude_blocks_strips_generated_section(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        f.write("a\nb\n<!-- gen:start -->\nx\ny\nz\n<!-- gen:end -->\nc\n")
        f.close()
        blocks = [("<!-- gen:start -->", "<!-- gen:end -->")]
        self.assertEqual(check_budget.count_lines(f.name), 8)
        self.assertEqual(check_budget.count_lines(f.name, blocks), 4)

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

    def test_missing_config_file_fails(self):
        self.assertEqual(
            check_budget.main(["--config", "/nonexistent/harness.json"]), 1)


if __name__ == "__main__":
    unittest.main()
