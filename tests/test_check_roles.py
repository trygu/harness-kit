import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location(
    "check_roles", SCRIPTS / "check-roles.py")
check_roles = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_roles)


def write_role(root, agent_body=None, skill_body=None,
               agent_path=".opencode/agents/arch.md",
               skill_path=".opencode/skills/arch/SKILL.md"):
    """A wired role: an agent launcher routing to a described skill."""
    root = Path(root)
    agent = root / agent_path
    agent.parent.mkdir(parents=True, exist_ok=True)
    agent.write_text(agent_body if agent_body is not None else
                     f"You are the architect. Read `{skill_path}` first.\n")
    skill = root / skill_path
    skill.parent.mkdir(parents=True, exist_ok=True)
    skill.write_text(skill_body if skill_body is not None else
                     "---\ndescription: Architecture domain\n---\n\n"
                     "Role detail.\n")
    return {"name": "Architect", "agent": agent_path, "skill": skill_path}


class RolesTests(unittest.TestCase):
    def run_checker(self, tmp, roles):
        config = Path(tmp) / "harness.json"
        config.write_text(json.dumps({"roles": roles}))
        err, out = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            rc = check_roles.main(["--root", tmp, "--config", str(config)])
        return rc, err.getvalue(), out.getvalue()

    def test_no_roles_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, _, out = self.run_checker(tmp, [])
            self.assertEqual(rc, 0)
            self.assertIn("nothing to check", out)

    def test_wired_role_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = write_role(tmp)
            rc, err, out = self.run_checker(tmp, [role])
            self.assertEqual(rc, 0, err)
            self.assertIn("1 role wired", out)

    def test_missing_agent_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = write_role(tmp)
            (Path(tmp) / role["agent"]).unlink()
            rc, err, _ = self.run_checker(tmp, [role])
            self.assertEqual(rc, 1)
            self.assertIn("agent not found", err)

    def test_missing_skill_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = write_role(tmp)
            (Path(tmp) / role["skill"]).unlink()
            rc, err, _ = self.run_checker(tmp, [role])
            self.assertEqual(rc, 1)
            self.assertIn("skill not found", err)

    def test_agent_must_route_to_exact_skill_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = write_role(tmp, agent_body="You are the architect.\n")
            rc, err, _ = self.run_checker(tmp, [role])
            self.assertEqual(rc, 1)
            self.assertIn("does not route", err)
            self.assertIn(role["skill"], err)

    def test_skill_needs_a_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = write_role(tmp, skill_body="---\nmode: subagent\n---\n\n"
                                              "No description here.\n")
            rc, err, _ = self.run_checker(tmp, [role])
            self.assertEqual(rc, 1)
            self.assertIn("no description", err)

    def test_duplicate_names_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = write_role(tmp)
            rc, err, _ = self.run_checker(tmp, [role, role])
            self.assertEqual(rc, 1)
            self.assertIn("duplicate role name", err)

    def test_record_needs_name_agent_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, err, _ = self.run_checker(tmp, [{"name": "Architect"}])
            self.assertEqual(rc, 1)
            self.assertIn("needs name, agent and skill", err)

    def test_roles_must_be_a_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, err, _ = self.run_checker(tmp, {"name": "Architect"})
            self.assertEqual(rc, 1)
            self.assertIn("must be a list", err)


if __name__ == "__main__":
    unittest.main()