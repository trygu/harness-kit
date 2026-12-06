# Project Harness

Always-loaded core. Rules and a map, not knowledge. Keep it under the line
budget (`scripts/check-budget.py`). Push detail into `rules/`, `HARNESS.md`
and the project's own docs. Pointers must resolve
(`scripts/check-pointers.py`); unreferenced docs are stale
(`scripts/check-orphans.py`).

## 1. Working memory

- This file is the model's working memory. Keep it small: rules and pointers.
- Never inline a mechanic that has a source of truth elsewhere. Point at it.
- The budget is enforced, not aspirational. `rules/context-budget.md`.

## 2. Single source of truth

- One source of truth per concern. The core never duplicates it.
- Declare this project's sources of truth in section 5 and keep copies at zero.
- `rules/single-source-of-truth.md`.

## 3. Lifecycle

- Finished work leaves the live tree: summarize into `ARCHIVE.md`, delete the
  file, git history keeps the full text.
- `ARCHIVE.md` is append-only with a generated index (`scripts/archive-index.py`).
- A doc nothing references and no one maintains is stale by definition.
- `rules/lifecycle.md`.

## 4. Enforcement

- A rule alone is aspirational. The ladder is rule, script, test, CI;
  the test is written first (`rules/tdd.md`).
- `scripts/check-all.py` runs every checker; `init.sh` validates and lists slots.
- `rules/enforcement.md`.

## 5. Project map

- Harness meta: `HARNESS.md`, `README.md`.
- Rules: `rules/context-budget.md`, `rules/single-source-of-truth.md`,
  `rules/lifecycle.md`, `rules/enforcement.md`, `rules/tdd.md`,
  `rules/done.md`, `rules/code-intelligence.md`,
  `rules/one-way-doors.md`, `rules/product-clean.md`,
  `rules/conventional-commits.md`, `rules/agent-roles.md`.
- Adoption runbook: `runbooks/adoption.md`.
- Code intelligence: `runbooks/gitnexus.md`.
- Archive: `ARCHIVE.md`.
- Done is proven by: `scripts/check-all.py` and the unit tests under
  `tests/`.

## 6. Checks

- `scripts/check-pointers.py`, `scripts/check-orphans.py`,
  `scripts/check-budget.py`, `scripts/check-fill.py`,
  `scripts/check-status.py`, `scripts/check-tdd.py`,
  `scripts/check-product.py`, `scripts/check-roles.py`,
  `scripts/check-commits.py`, `scripts/archive-index.py`, driven
  together by `scripts/check-all.py`.
- Project facts for the checkers: harness.json at the repo root; schema and
  defaults in `HARNESS.md`.

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **agent-harness** (382 symbols, 633 relationships, 4 execution flows).

> Index stale? Run `node .gitnexus/run.cjs analyze --index-only` from the project root — it auto-selects an available runner. No `.gitnexus/run.cjs` yet? Bootstrap with `npx`, `bunx`, or `pnpm dlx` — e.g. `bunx gitnexus@latest analyze` (npm 11 npx crash; #1939).

## Always Do

- **MUST run impact before editing.** Use `impact({target: "symbolName", direction: "upstream"})` or `node .gitnexus/run.cjs impact "symbolName" --direction upstream --repo .`; report callers, processes, and risk. Never substitute grep for graph analysis.
- **MUST analyze graph changes before committing.** Use `detect_changes({scope: "all"})` (MCP) or `node .gitnexus/run.cjs detect-changes --scope all --repo .` (CLI fallback). `partial: true` or `truncated: true` is not a clean check — a zero means unseen, not unaffected; re-run it. For regression review: `detect_changes({scope: "compare", base_ref: "main"})` or `node .gitnexus/run.cjs detect-changes --scope compare --base-ref "main" --repo .`.
- MUST warn on HIGH/CRITICAL `risk` pre-edit; never use `riskSharedAxes` to waive a HIGH/CRITICAL `risk` warning. Compare File/symbol: MCP File omits axes; Graph-RAG expands File.
- **MUST treat `risk: UNKNOWN` as unresolved, not as low.** An empty caller set is not evidence the symbol is unused — it can also mean the callers are not resolvable by the index (plain-object property access, dynamic dispatch, cross-language calls). `impact` pairs `UNKNOWN` with a `riskNote` saying so. Confirm with a text search before treating the symbol as safe to change or delete; do not proceed on the strength of a zero.
- **MUST use `query({search_query: "concept"})` for concepts/flows, `context({name: "symbolName"})` for a named symbol, or `impact` for blast radius, on read-only callers, dependencies, imports, or execution flow.** Graph first; text search only for empty/`UNKNOWN`/literals.
- For security review, `explain({target: "fileOrSymbol"})` lists taint findings (source→sink flows; needs `analyze --pdg`).

## Never Do

- NEVER edit a function, class, or method before MCP/CLI impact analysis.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis, and never read `UNKNOWN` as an all-clear — it means the walk could not answer, which is the one verdict that requires confirming by other means.
- NEVER rename symbols with find-and-replace — use `rename` which understands the call graph.
- NEVER commit before MCP/CLI graph change analysis.

## Resources

| Resource | Use for |
| --- | --- |
| `gitnexus://repo/agent-harness/context` | Codebase overview, check index freshness |
| `gitnexus://repo/agent-harness/clusters` | All functional areas |
| `gitnexus://repo/agent-harness/processes` | All execution flows |
| `gitnexus://repo/agent-harness/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
| --- | --- |
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
