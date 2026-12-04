# Harness

What this harness guarantees, and how a project extends it. The always-loaded
core is `AGENTS.md`; this file is the manual, read it on demand.

## Guarantees

A project using this harness has, by construction:

1. A small always-loaded core under an enforced line budget.
2. One source of truth per concern, with duplication checked to zero.
3. Generated content owned by a generator with a `--check` mode and CI.
4. A lifecycle rule that moves finished work out of the live tree.
5. An enforcement ladder: rule, script, test, CI, so drift is loud and automatic.

## The checkers

| Script | Enforces |
| --- | --- |
| `scripts/check-budget.py` | the core file stays under the line budget |
| `scripts/check-pointers.py` | every path the core references resolves |
| `scripts/check-orphans.py` | every live doc has at least one referrer |
| `scripts/check-status.py` | runbooks carry a status line |
| `scripts/archive-index.py` | the archive index matches its sections |
| `scripts/check-all.py` | all of the above, in one command |

Each checker is a small script with a unit test under `tests/`. CI runs
`scripts/check-all.py` on every pull request (`.github/workflows/drift.yml`).

## Extending it

Add a checker only when a project earns it. The pattern is always the same:

1. A rule file in `rules/` stating the concern in one short paragraph.
2. A script in `scripts/` with a pure function and a `main()` returning an exit
   code, plus a `--check` mode where it can mutate.
3. A unit test in `tests/` using a temporary fixture, not the live repo.
4. A line in `AGENTS.md` section 6 pointing at it, and a step in
   `scripts/check-all.py`.

Keep `AGENTS.md` small. If a rule grows past a few lines, move it to `rules/`
and leave a pointer.

## What does not belong here

- Project domain facts. Those live in the project's own `AGENTS.md` section 5.
- A rule for every possible concern. Over-generalizing recreates the monolith
  the harness exists to prevent. Ship the minimum and let projects grow.
