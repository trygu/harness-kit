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


if __name__ == "__main__":
    unittest.main()
