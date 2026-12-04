# Project Harness

Always-loaded core. Rules and a map, not knowledge. Keep it under the line
budget (`scripts/check-budget.py`). Push detail into `rules/`, `HARNESS.md`
and the project's own docs. Pointers must resolve
(`scripts/check-pointers.py`); unreferenced docs are stale
(`scripts/check-orphans.py`). Run `scripts/check-all.py` to prove green.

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

- A rule alone is aspirational. Rule, then script, then test, then CI.
- `scripts/check-all.py` runs every checker; `init.sh` validates and lists slots.
- `rules/enforcement.md`.

## 5. Project map

<!-- FILL: declare this project's sources of truth, layout, build and release.
Paste the skeleton from `templates/project-facts.md` here, then delete this
marker and the one in that file. -->

- Harness meta: `HARNESS.md`, `README.md`.
- Rules: `rules/context-budget.md`, `rules/single-source-of-truth.md`,
  `rules/lifecycle.md`, `rules/enforcement.md`.
- Adoption runbook: `runbooks/adoption.md`.
- Archive: `ARCHIVE.md`.

## 6. Checks

- `scripts/check-pointers.py`, `scripts/check-orphans.py`,
  `scripts/check-budget.py`, `scripts/check-status.py`,
  `scripts/archive-index.py`, driven together by `scripts/check-all.py`.
- Project facts for the checkers: harness.json at the repo root; schema and
  defaults in `HARNESS.md`.
