import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "add_product", SCRIPTS / "add-product.py")
add_product = importlib.util.module_from_spec(spec)
spec.loader.exec_module(add_product)


class PureLogicTests(unittest.TestCase):
    def test_needs_file_transport_local(self):
        for url in ("/Users/x/tod", "./tod", "../tod", "file:///path/tod"):
            self.assertTrue(add_product.needs_file_transport(url), url)

    def test_no_file_transport_for_remotes(self):
        for url in ("https://github.com/x/tod.git", "git@github.com:x/tod.git",
                    "git://host/tod", "ssh://host/tod"):
            self.assertFalse(add_product.needs_file_transport(url), url)

    def test_product_name(self):
        cases = {
            "https://github.com/x/tod.git": "tod",
            "https://github.com/x/tod": "tod",
            "/Users/x/tod": "tod",
            "file:///path/tod": "tod",
            "git@github.com:x/tod.git": "tod",
            "git@github.com:tod.git": "tod",
        }
        for url, want in cases.items():
            self.assertEqual(add_product.product_name(url), want, url)

    def test_submodule_command_local_has_flag(self):
        cmd = add_product.submodule_command("/Users/x/tod", "tod")
        self.assertIn("protocol.file.allow=always", cmd)
        self.assertIn("submodule", cmd)
        self.assertIn("add", cmd)
        self.assertEqual(cmd[-2:], ["/Users/x/tod", "repos/tod"])

    def test_submodule_command_remote_no_flag(self):
        cmd = add_product.submodule_command(
            "https://github.com/x/tod.git", "tod")
        self.assertNotIn("protocol.file.allow=always", cmd)
        self.assertEqual(cmd[-2:], ["https://github.com/x/tod.git", "repos/tod"])

    def test_unsafe_name_rejected(self):
        for bad in ("", "   ", ".", "..", "a/b", "-rf", "../x"):
            with self.assertRaises(ValueError, msg=bad):
                add_product.validate_name(bad)


class IntegrationTests(unittest.TestCase):
    """The whole point is a local-path product; prove it actually lands."""

    def _git(self, args, cwd):
        env = dict(os.environ)
        env.setdefault("GIT_AUTHOR_NAME", "test")
        env.setdefault("GIT_AUTHOR_EMAIL", "test@example.com")
        env.setdefault("GIT_COMMITTER_NAME", "test")
        env.setdefault("GIT_COMMITTER_EMAIL", "test@example.com")
        subprocess.run(["git"] + args, cwd=cwd, check=True, env=env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def test_add_local_product_as_submodule(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            product = tmp / "product"
            product.mkdir()
            self._git(["init", "-q"], product)
            (product / "hello.md").write_text("product\n")
            self._git(["add", "-A"], product)
            self._git(["commit", "-qm", "feat: product"], product)

            super_root = tmp / "super"
            super_root.mkdir()
            self._git(["init", "-q"], super_root)
            (super_root / "README.md").write_text("harness\n")
            self._git(["add", "-A"], super_root)
            self._git(["commit", "-qm", "feat: init"], super_root)

            rc = add_product.main(
                [str(product), "myprod", "--root", str(super_root)])
            self.assertEqual(rc, 0)
            added = super_root / "repos" / "myprod"
            self.assertTrue((added / "hello.md").is_file())
            self.assertTrue((super_root / ".gitmodules").is_file())


if __name__ == "__main__":
    unittest.main()