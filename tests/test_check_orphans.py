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

    def test_scan_glob_scopes_to_toplevel(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "top.md").write_text("t")
            (root / "docs" / "adr").mkdir()
            (root / "docs" / "adr" / "deep.md").write_text("d")
            (root / "AGENTS.md").write_text("See `docs/top.md`.\n")
            self.assertEqual(check_orphans.find_orphans(tmp),
                             ["docs/adr/deep.md"])
            self.assertEqual(
                check_orphans.find_orphans(tmp, scan=("docs/*.md",)), [])

    def test_config_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "top.md").write_text("t")
            (root / "docs" / "adr").mkdir()
            (root / "docs" / "adr" / "deep.md").write_text("d")
            (root / "AGENTS.md").write_text("See `docs/top.md`.\n")
            cfg = root / "harness.json"
            cfg.write_text('{"orphans": {"scan": ["docs/*.md"]}}')
            self.assertEqual(
                check_orphans.main(["--config", str(cfg), "--root", tmp]), 0)

    def test_exempt_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(tmp, referenced=False)
            self.assertEqual(
                check_orphans.find_orphans(tmp, exempt=("a.md", "b.md")), [])

    def test_mutual_references_are_still_orphans(self):
        # Reachability, not referrer count: two abandoned docs that cite
        # each other are each "referenced", but the core never reaches
        # them, so both are orphans.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rules").mkdir()
            (root / "rules" / "a.md").write_text("See `rules/b.md`.\n")
            (root / "rules" / "b.md").write_text("See `rules/a.md`.\n")
            (root / "AGENTS.md").write_text("Nothing referenced.\n")
            self.assertEqual(sorted(check_orphans.find_orphans(tmp)),
                             ["rules/a.md", "rules/b.md"])


if __name__ == "__main__":
    unittest.main()
