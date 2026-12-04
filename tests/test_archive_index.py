import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "archive_index", SCRIPTS / "archive-index.py")
archive_index = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive_index)

FIXTURE = """# Archive

## One (2026-01-01)

Body.

## Two (2026-01-02)

Body.
"""


class SlugTests(unittest.TestCase):
    def slug(self, title):
        return archive_index.slug(title, set())

    def test_version_dots_and_colons_are_stripped(self):
        self.assertEqual(self.slug("0.8.1 train: shipped (2026-11-13)"),
                         "081-train-shipped-2026-11-13")

    def test_duplicate_titles_get_dedup_suffixes(self):
        seen = set()
        first = archive_index.slug("Same Title", seen)
        second = archive_index.slug("Same Title", seen)
        self.assertEqual([first, second], ["same-title", "same-title-1"])


class IndexTests(unittest.TestCase):
    def test_inserts_index_before_first_section_when_missing(self):
        updated = archive_index.splice(
            FIXTURE, archive_index.build_index(archive_index.section_titles(FIXTURE)))
        self.assertIn("- [One (2026-01-01)](#one-2026-01-01)", updated)
        self.assertLess(updated.index("## Index"), updated.index("## One"))

    def test_regeneration_is_idempotent(self):
        once = archive_index.splice(
            FIXTURE, archive_index.build_index(archive_index.section_titles(FIXTURE)))
        twice = archive_index.splice(
            once, archive_index.build_index(archive_index.section_titles(once)))
        self.assertEqual(once, twice)

    def test_check_flags_drift_after_new_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ARCHIVE.md"
            path.write_text(FIXTURE, encoding="utf-8")
            self.assertEqual(archive_index.main(["--check", "--file", str(path)]), 1)
            archive_index.main(["--file", str(path)])
            self.assertEqual(archive_index.main(["--check", "--file", str(path)]), 0)


if __name__ == "__main__":
    unittest.main()
