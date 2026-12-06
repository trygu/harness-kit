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