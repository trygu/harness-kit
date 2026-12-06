#!/usr/bin/env python3
"""Shared loader for harness.json, the project's declarative checker facts.

The checkers read their project-specific knobs (budget exclusions, pointer
skip prefixes, orphan scan scope, runbook list) from an optional
harness.json at the repo root. Every key is optional: an absent section or
key falls back to the built-in default. Full-line // comments are allowed,
so a copy can stay annotated.

An explicit path that does not exist raises FileNotFoundError: a typo in a
--config flag must not pass silently as defaults.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMENT_RE = re.compile(r"(?m)^\s*//.*$")


def load(path=None):
    """The config dict, or {} when the default file is absent.

    path=None means the repo-root harness.json. An explicit path is read
    as-is and must exist.
    """
    target = Path(path) if path is not None else ROOT / "harness.json"
    if not target.is_file():
        if path is not None:
            raise FileNotFoundError(path)
        return {}
    text = COMMENT_RE.sub("", target.read_text(encoding="utf-8"))
    return json.loads(text)


def section(config, name):
    """One checker's slice of the config, {} when undeclared."""
    return config.get(name) or {}


def resolve_core(root, cli, cfg):
    """The core file to check: the CLI value wins, then the config's core,
    else AGENTS.md. A relative value resolves against root, never the CWD
    — checkers must not depend on where they were invoked.
    """
    path = Path(cli or cfg.get("core") or "AGENTS.md")
    return path if path.is_absolute() else Path(root) / path