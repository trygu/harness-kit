# agent-harness

A small, enforceable harness for coding-agent projects. It keeps the
always-loaded context minimal, gives every concern one source of truth, and
turns discipline into scripts and CI so drift is caught automatically.

Read `HARNESS.md` for the guarantees and the checker table. Start with
`AGENTS.md`, the always-loaded core.

## Quickstart

```
./init.sh          # validate the layout and list the slots to fill
```

`init.sh` runs every checker against the repo and flags any leftover `FILL`
markers in the core. `templates/project-facts.md` is the slot template: copy
it into section 5 of `AGENTS.md`, replace it with your own facts, then keep
`scripts/check-all.py` green. Checkers read optional project facts from a
`harness.json` at the repo root; the schema and defaults are in `HARNESS.md`.

## Layout

```
AGENTS.md          always-loaded core: rules and a map
HARNESS.md         the manual: guarantees, checkers, how to extend
rules/             the discipline, one file per concern
runbooks/          operational guides, each with a status line
scripts/           the checkers and the archive generator
tests/             a unit test per checker
.github/           CI that runs every checker on pull request
ARCHIVE.md         append-only log with a generated index
init.sh            validate and list slots
```
