import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_orphans", SCRIPTS / "check-orphans.py")
check_orphans = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_orphans)


class OrphanTests(unittest.TestCase):
    def build(self, root, referenced):
        root = Path(root)
        (root / "rules").mkdir(exist_ok=True)
        (root / "rules" / "a.md").write_text("rule a")
        (root / "rules" / "b.md").write_text("rule b")
        body = "See `rules/a.md`.\n" if referenced else "Nothing referenced.\n"
        (root / "AGENTS.md").write_text(body)

    def test_referenced_not_orphan(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(tmp, referenced=True)
            self.assertEqual(check_orphans.find_orphans(tmp), ["rules/b.md"])

    def test_all_orphan_when_unreferenced(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(tmp, referenced=False)
            self.assertEqual(sorted(check_orphans.find_orphans(tmp)),
                             ["rules/a.md", "rules/b.md"])

    def test_main_passes_when_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(tmp, referenced=True)
            (Path(tmp) / "rules" / "b.md").write_text("b")
            (Path(tmp) / "AGENTS.md").write_text("See `rules/a.md` and `rules/b.md`.\n")
            self.assertEqual(check_orphans.main(["--root", tmp]), 0)


if __name__ == "__main__":
    unittest.main()
