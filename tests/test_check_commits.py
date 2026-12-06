import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_commits", SCRIPTS / "check-commits.py")
check_commits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_commits)


class HeaderTests(unittest.TestCase):
    def test_valid_headers(self):
        for s in ["feat: add x", "fix(parser): handle edge",
                  "docs(readme)!: drop old", "chore: bump", "ci: workflow",
                  "test: add case", "refactor: split", "perf: cache",
                  "build: deps", "style: fmt", "revert: undo feat: x"]:
            self.assertTrue(check_commits.is_conventional(s), s)

    def test_invalid_headers(self):
        for s in ["add x", "Feat: add x", "feat:add x", "feature: add x",
                  "feat: ", "feat(scope with space): x", "feats: x",
                  "feat(x!): y"]:
            self.assertFalse(check_commits.is_conventional(s), s)


class MainTests(unittest.TestCase):
    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, check=True,
                              capture_output=True)

    def repo(self, tmp, message):
        self.git(tmp, "init", "-q")
        self.git(tmp, "config", "user.email", "t@t")
        self.git(tmp, "config", "user.name", "t")
        (Path(tmp) / "f").write_text("x\n")
        self.git(tmp, "add", ".")
        self.git(tmp, "commit", "-qm", message)

    def run_checker(self, argv):
        err = io.StringIO()
        out = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            rc = check_commits.main(argv)
        return rc, err.getvalue(), out.getvalue()

    def test_default_checks_only_head(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, "bad message")
            (Path(tmp) / "f").write_text("y\n")  # second commit
            self.git(tmp, "add", ".")
            self.git(tmp, "commit", "-qm", "feat: good")
            rc, _, _ = self.run_checker(["--root", tmp])
            self.assertEqual(rc, 0)

    def test_range_audits_whole_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, "feat: first")
            self.repo2(tmp, "bad message")
            rc, err, _ = self.run_checker(["--root", tmp, "--range", "--all"])
            self.assertEqual(rc, 1)
            self.assertIn("bad message", err)

    def repo2(self, tmp, message):
        (Path(tmp) / "g").write_text("y\n")
        self.git(tmp, "add", ".")
        self.git(tmp, "commit", "-qm", message)

    def test_non_repo_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, _, out = self.run_checker(["--root", tmp])
            self.assertEqual(rc, 0)
            self.assertIn("nothing to check", out)

    def test_empty_repo_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.git(tmp, "init", "-q")
            rc, _, out = self.run_checker(["--root", tmp])
            self.assertEqual(rc, 0)
            self.assertIn("nothing to check", out)

    def test_merge_commit_is_exempt(self):
        # GitHub's PR flow creates merge commits with git's own subject
        # ("Merge branch ...", "Merge pull request ..."); git-generated
        # subjects are exempt, human-written ones are not.
        with tempfile.TemporaryDirectory() as tmp:
            self.git(tmp, "init", "-q")
            self.git(tmp, "config", "user.email", "t@t")
            self.git(tmp, "config", "user.name", "t")
            branch = self.git(tmp, "symbolic-ref", "--short",
                              "HEAD").stdout.decode().strip()

            def commit(name, message):
                (Path(tmp) / name).write_text("x\n")
                self.git(tmp, "add", ".")
                self.git(tmp, "commit", "-qm", message)

            commit("a", "feat: base")
            self.git(tmp, "checkout", "-qb", "side")
            commit("b", "fix: side work")
            self.git(tmp, "checkout", "-q", branch)
            commit("c", "docs: main work")
            self.git(tmp, "merge", "--no-ff", "-qm",
                     "Merge branch 'side'", "side")
            rc, _, _ = self.run_checker(["--root", tmp])
            self.assertEqual(rc, 0)
            rc, err, _ = self.run_checker(
                ["--root", tmp, "--range", "--all"])
            self.assertEqual(rc, 0, err)

    def test_bad_range_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.repo(tmp, "feat: x")
            rc, err, _ = self.run_checker(
                ["--root", tmp, "--range", "no-such-ref..HEAD"])
            self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()