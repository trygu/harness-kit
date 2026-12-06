# Harness

What this harness guarantees, and how a project extends it. The always-loaded
core is `AGENTS.md`; this file is the manual, read it on demand.

## Guarantees

A project using this harness has, by construction:

1. A small always-loaded core under an enforced line budget.
2. One source of truth per concern: docs the core cannot reach and broken
   pointers are caught; semantic duplication stays a review concern, not a
   machine check.
3. Generated content owned by a generator with a `--check` mode and CI.
4. A lifecycle rule that moves finished work out of the live tree.
5. An enforcement ladder: rule, script, test, CI, so drift is loud and automatic.

## The checkers

| Script | Enforces |
| --- | --- |
| `scripts/check-budget.py` | the core file stays under the line budget |
| `scripts/check-fill.py` | slot markers are gone from the core once filled |
| `scripts/check-pointers.py` | every path the core references resolves |
| `scripts/check-orphans.py` | every live doc is reachable from the entry points |
| `scripts/check-status.py` | runbooks carry a status line |
| `scripts/check-tdd.py` | every checker ships with a test |
| `scripts/check-product.py` | product repos stay free of agent artifacts |
| `scripts/check-commits.py` | every commit subject is a conventional commit |
| `scripts/check-roles.py` | agent role launchers route to their canonical skills |
| `scripts/archive-index.py` | the archive index matches its sections |
| `scripts/check-all.py` | all of the above, in one command |

Each checker is a small script with a unit test under `tests/`. CI runs
`scripts/check-all.py` on every pull request (`.github/workflows/drift.yml`).

## Project configuration

Project facts the checkers need live in an optional `harness.json` at the repo
root, copied from `templates/harness.json`. Every key is optional; an absent
key falls back to the built-in default, and CLI flags override the file.

| Section | Key | Default | Purpose |
| --- | --- | --- | --- |
| budget | lines | 150 | line budget for the core file |
| budget | exclude_blocks | [] | marker pairs whose generated blocks are not counted |
| fill | core | AGENTS.md | file scanned for leftover slot markers |
| fill | placeholders | false | also flag ALL-CAPS angle-bracket tokens, e.g. `<PROJECT-NAME>`, as leftover slots |
| pointers | match | path | path: tokens with a slash or extension; extension: extension-bearing tokens only |
| pointers | skip_prefixes | [] | prefixes the repo does not own, e.g. external checkouts |
| orphans | scan | rules, runbooks, docs, recursive | globs of live docs |
| orphans | entry_points | AGENTS.md, HARNESS.md, README.md, ARCHIVE.md | doc names exempt from the orphan check |
| status | runbooks | runbooks/ | runbook files or directories that must carry a status line |
| product | paths | [] | product repos to scan; empty skips the check |
| product | forbidden | built-in | deny-list of agent-artifact names; replaces the default |
| product | allow | [] | deny-list matches tolerated here; a directory entry tolerates its subtree |
| product | skip_dirs | built-in | dirs the scan never descends into, incl. .gitnexus |
| roles | (the list) | [] | one {name, agent, skill} record per agent role; empty skips the check |

A real configuration, from a project whose core carries a generated indexer
block, whose live docs are top-level files, and whose runbooks live in docs/:

```json
{
  "budget": {"lines": 360,
             "exclude_blocks": [["<!-- gitnexus:start -->",
                                 "<!-- gitnexus:end -->"]]},
  "pointers": {"match": "extension", "skip_prefixes": ["repos/"]},
  "orphans": {"scan": ["docs/*.md"]},
  "status": {"runbooks": ["docs/cran-submission.md",
                          "docs/cran-preparation.md"]}
}
```

## Extending it

Add a checker only when a project earns it. One human correction earns one:
the fix a person has to make becomes the specification for a deterministic
check, not another prose rule. The pattern is always the same:

1. A rule file in `rules/` stating the concern in one short paragraph.
2. A failing unit test in `tests/` using a temporary fixture, not the live
   repo — the contract first, per `rules/tdd.md`.
3. The script in `scripts/` that turns it green: a pure function and a
   `main()` returning an exit code, plus a `--check` mode where it can mutate.
4. A line in `AGENTS.md` section 6 pointing at it, and a step in
   `scripts/check-all.py`.

Keep `AGENTS.md` small. If a rule grows past a few lines, move it to `rules/`
and leave a pointer.

## What does not belong here

- Project domain facts. Those live in the project's own `AGENTS.md` section 5.
- A rule for every possible concern. Over-generalizing recreates the monolith
  the harness exists to prevent. Ship the minimum and let projects grow.
