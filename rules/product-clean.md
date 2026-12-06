# Product-clean

The product repo holds product code. Agent instructions, skills, and MCP
config live in the harness superproject, never in the product — the code
repo is what everyone else sees, and it should see only the product.

- Declare the products in harness.json (`product.paths`);
  `scripts/check-product.py` scans each working tree and fails on any
  banned name — `CLAUDE.md`, `AGENTS.md`, `.claude/`, `.opencode/`, and
  their kind. Uncommitted counts: pollution is caught before the commit.
- A declared product that is missing — or an empty directory, the shape
  of an uninitialized submodule — fails the scan too; `init.sh` fails
  loudly on uninitialized submodules and CI checks them out recursively
  (`runbooks/adoption.md`).
- The one exception is gitnexus: `.gitnexus/` is a local, gitignored
  index (`runbooks/gitnexus.md`), never committed, never a violation.
- A project whose tooling genuinely needs a banned path declares it in
  `product.allow`. Exceptions are written down, not silent.
- Superproject topology and the snapshot commit that pairs rules with
  product version: `runbooks/adoption.md`.