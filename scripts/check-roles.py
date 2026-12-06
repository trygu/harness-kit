#!/usr/bin/env python3
"""Agent roles are wired: every launcher exists and routes to its skill.

Agents are bounded by their domain (rules/agent-roles.md): one launcher
per role, one canonical skill owning the domain detail. Roles declared
in harness.json — a list of {name, agent, skill} records — are the
wiring contract, and this checker proves the wiring: the launcher file
exists, the canonical skill exists and carries a description, the
launcher routes to the exact skill path, and no two roles share a name.

What a role may do is the role's own business — opencode permissions
deny-lists and review receipts live in the launcher and the skill. The
wiring is the harness's.

No roles declared: nothing to check, pass.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness_config


def wiring_errors(roles, root):
    """Errors for declared roles, paths resolved against root."""
    errors = []
    names = set()
    for role in roles:
        if (not isinstance(role, dict)
                or not {"name", "agent", "skill"} <= set(role)):
            errors.append(f"role record needs name, agent and skill: "
                          f"{role!r}")
            continue
        name, agent_rel, skill_rel = role["name"], role["agent"], role["skill"]
        if name in names:
            errors.append(f"duplicate role name: {name}")
        names.add(name)
        agent = Path(agent_rel)
        skill = Path(skill_rel)
        if not agent.is_absolute():
            agent = Path(root) / agent
        if not skill.is_absolute():
            skill = Path(root) / skill
        if not agent.is_file():
            errors.append(f"{name}: agent not found: {agent_rel}")
            continue
        if not skill.is_file():
            errors.append(f"{name}: skill not found: {skill_rel}")
            continue
        if skill_rel not in agent.read_text(encoding="utf-8"):
            errors.append(f"{name}: agent does not route to the exact "
                          f"skill path: {skill_rel}")
        described = any(
            line.split("description:", 1)[1].strip()
            for line in skill.read_text(encoding="utf-8").splitlines()
            if line.strip().startswith("description:"))
        if not described:
            errors.append(f"{name}: skill has no description: {skill_rel}")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=None, help="path to harness.json")
    parser.add_argument("--root", default=None,
                        help="repo root the role paths resolve against")
    args = parser.parse_args(argv)
    try:
        cfg = harness_config.load(args.config)
    except FileNotFoundError as exc:
        print(f"harness config not found: {exc}", file=sys.stderr)
        return 1
    roles = cfg.get("roles") or []
    if not roles:
        print("no roles declared; nothing to check")
        return 0
    if not isinstance(roles, list):
        print("roles must be a list of {name, agent, skill} records",
              file=sys.stderr)
        return 1
    root = Path(args.root) if args.root else ROOT
    errors = wiring_errors(roles, root)
    for error in errors:
        print(f"role wiring: {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"{len(roles)} role{'s' if len(roles) != 1 else ''} wired")
    return 0


if __name__ == "__main__":
    sys.exit(main())