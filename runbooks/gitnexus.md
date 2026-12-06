# GitNexus: code intelligence

**Status:** current. Install, wiring, indexing, refresh — the mechanics
behind `rules/code-intelligence.md`.

GitNexus indexes a repository into a local knowledge graph and serves it to
agents over MCP (`gitnexus mcp`, stdio). Agents query it instead of guessing
at structure: `query`, `context`, `impact`, `trace`, `detect_changes`.

## Install and wire — once per machine

```
npm install -g gitnexus
gitnexus setup
```

`setup` registers the MCP server and skills for every detected editor —
Claude Code, OpenCode, Cursor, Codex, and others — writing each client's
config itself. Do not hand-edit what it manages. Verify with
`gitnexus doctor` and the editor's MCP list; stay current with
`gitnexus update`.

## Index — once per repo, refresh when it warns

```
gitnexus analyze            # the harness repo itself
gitnexus analyze <product>  # every product the harness shepherds
gitnexus list               # everything indexed, machine-wide
gitnexus status             # freshness of the current repo
```

The MCP `All Indexed Repositories` resource — or `gitnexus status` — reports
staleness per repo; re-analyze when it warns, because a stale index is a
wrong answer. A harness shepherding several repos can link them into a group
for cross-repo traces (`group_list`, `group_sync`).

## Artifacts stay local

`analyze` writes `.gitnexus/` — index, caches, a pinned `run.cjs` runner.
Local state, never committed — and because the product scan skips
`.gitnexus/` wholesale, nothing but the gitignore and review enforces it.
In every repo:

```
echo ".gitnexus/" >> .gitignore
```

This is the one AI artifact a product repo may hold, and only in this form:
an uncommitted local index. Committed agent tooling — instructions, skills,
MCP config — belongs in the harness repo, never in the product; the
boundary is `rules/product-clean.md`, enforced by `scripts/check-product.py`.

## What analyze leaves in the repo

- `.gitnexus/` — the index: local, gitignored, never committed.
- A managed block in the core (`AGENTS.md`) between `<!-- gitnexus:start -->`
  and `<!-- gitnexus:end -->` markers: the operational contract — impact
  before editing, `detect_changes` before committing. Committed, but
  excluded from the line budget via `budget.exclude_blocks`, and the
  pointers inside it covered via `pointers.skip_prefixes` — a fresh clone
  has no `.gitnexus/` and the pointer check must not fail on it. This
  repo's harness.json is the worked example.
- Per-editor files — Claude Code's `CLAUDE.md`, `.claude/skills/`: the same
  contract in each editor's dialect. Regenerable; gitignored here. The
  managed core block is the copy that ships.