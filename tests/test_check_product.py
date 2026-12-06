import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_product", SCRIPTS / "check-product.py")
check_product = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_product)


class ProductTests(unittest.TestCase):
    def product(self, tmp, artifacts=(), clean=("src/app.py", "README.md")):
        """A product tree with the given artifact paths planted in it."""
        root = Path(tmp)
        prod = root / "repos" / "demo"
        for name in clean:
            p = prod / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("code\n")
        for artifact in artifacts:
            p = prod / artifact
            p.parent.mkdir(parents=True, exist_ok=True)
            if artifact.endswith("/"):
                p.mkdir(parents=True, exist_ok=True)
            else:
                p.write_text("junk\n")
        return root, prod

    def cfg(self, root, **section):
        cfg = root / "harness.json"
        cfg.write_text(json.dumps({"product": section}))
        return str(cfg)

    def run_checker(self, argv):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = check_product.main(argv)
        return rc, err.getvalue()

    def test_clean_product_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(tmp)
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=[str(prod)])])
            self.assertEqual(rc, 0, err)

    def test_planted_claude_md_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(tmp, artifacts=["CLAUDE.md"])
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=[str(prod)])])
            self.assertEqual(rc, 1)
            self.assertIn("CLAUDE.md", err)

    def test_tool_dir_reported_once_not_per_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            # A banned name UNDER the banned dir: without the prune the
            # child would be reported too, and the count goes to 2.
            root, prod = self.product(tmp, artifacts=[".claude/skills/CLAUDE.md"])
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=[str(prod)])])
            self.assertEqual(rc, 1)
            self.assertEqual(err.count(".claude"), 1)

    def test_gitnexus_index_is_the_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(
                # .gitnexus is skipped wholesale: a banned name inside it
                # must stay invisible, so the fixture plants one.
                tmp, artifacts=[".gitnexus/run.cjs", ".gitnexus/AGENTS.md"])
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=[str(prod)])])
            self.assertEqual(rc, 0, err)

    def test_missing_declared_product_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, err = self.run_checker(["--config", self.cfg(
                root, paths=[str(root / "repos" / "ghost")])])
            self.assertEqual(rc, 1)
            self.assertIn("ghost", err)

    def test_no_products_declared_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, _ = self.run_checker(["--config", self.cfg(Path(tmp))])
            self.assertEqual(rc, 0)

    def test_banned_name_under_skipped_dir_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(
                tmp, artifacts=["node_modules/pkg/CLAUDE.md"])
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=[str(prod)])])
            self.assertEqual(rc, 0, err)

    def test_allow_rescues_a_declared_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(tmp, artifacts=["CLAUDE.md"])
            rc, err = self.run_checker(["--config", self.cfg(
                root, paths=[str(prod)], allow=["CLAUDE.md"])])
            self.assertEqual(rc, 0, err)

    def test_forbidden_replaces_the_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(
                tmp, artifacts=["CLAUDE.md", "SECRETS.md"])
            rc, err = self.run_checker(["--config", self.cfg(
                root, paths=[str(prod)], forbidden=["SECRETS.md"])])
            self.assertEqual(rc, 1)
            self.assertIn("SECRETS.md", err)
            self.assertNotIn("CLAUDE.md", err)

    def test_cli_product_overrides_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, prod = self.product(tmp, artifacts=["CLAUDE.md"])
            self.cfg(root, paths=[])
            rc, err = self.run_checker(
                ["--config", str(root / "harness.json"),
                 "--product", str(prod)])
            self.assertEqual(rc, 1)
            self.assertIn("CLAUDE.md", err)

    def test_string_paths_config_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = root / "harness.json"
            cfg.write_text(json.dumps({"product": {"paths": "repos/demo"}}))
            rc, err = self.run_checker(["--config", str(cfg)])
            self.assertEqual(rc, 1)
            self.assertIn("list", err)

    def test_root_and_dot_entries_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=["/", "."]),
                 "--root", str(root)])
            self.assertEqual(rc, 1)
            self.assertIn("subdirectory", err)

    def test_empty_declared_product_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "repos" / "empty").mkdir(parents=True)
            rc, err = self.run_checker(
                ["--config", self.cfg(root, paths=["repos/empty"]),
                 "--root", str(root)])
            self.assertEqual(rc, 1)
            self.assertIn("empty", err)


if __name__ == "__main__":
    unittest.main()