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
  `rules/one-way-doors.md`, `rules/product-clean.md`.
- Adoption runbook: `runbooks/adoption.md`.
- Code intelligence: `runbooks/gitnexus.md`.
- Archive: `ARCHIVE.md`.
- Done is proven by: `scripts/check-all.py` and the unit tests under
  `tests/`.

## 6. Checks

- `scripts/check-pointers.py`, `scripts/check-orphans.py`,
  `scripts/check-budget.py`, `scripts/check-fill.py`,
  `scripts/check-status.py`, `scripts/check-tdd.py`,
  `scripts/check-product.py`, `scripts/archive-index.py`, driven
  together by `scripts/check-all.py`.
- Project facts for the checkers: harness.json at the repo root; schema and
  defaults in `HARNESS.md`.
