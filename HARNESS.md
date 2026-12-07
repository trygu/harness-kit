# Harness

What this harness checks, its limits, and how a project extends it. The
always-loaded core is `AGENTS.md`; this file is the manual, read it on demand.

## Verification contract

A green run is deterministic evidence for the properties encoded by the
checkers, within the current configuration and scanned tree. It is not a
guarantee of product correctness or of compliance with every written rule.

The guides state the discipline; the sensors below check selected properties.
Semantic duplication, documentation truth, architectural fit, adequate test
coverage, lifecycle actions and role boundaries still need review. Runtime
permissions are the runtime's responsibility (`rules/agent-roles.md`). The kit
does not run the agent loop, archive work automatically or approve releases.

Declare the proof in `AGENTS.md` section 5 before work starts. Run the harness
checkers and unit tests, plus each attached product's declared proof inside
that product. Red means correct and rerun, or escalate if it cannot be made
green honestly (`rules/done.md`). Green satisfies that proof; human review
and explicit consent for one-way doors remain separate requirements
(`rules/one-way-doors.md`). The architecture diagram lives in `README.md`.

## The checkers

| Script | A passing run establishes |
| --- | --- |
| `scripts/check-budget.py` | counted core lines fit the configured budget, excluding declared generated blocks |
| `scripts/check-fill.py` | the core has no FILL comment markers; optional placeholder detection also passes |
| `scripts/check-pointers.py` | recognized backtick-quoted core paths exist, apart from declared skips |
| `scripts/check-orphans.py` | scanned live docs are reachable by filename/path mentions from configured entry-point names |
| `scripts/check-status.py` | required runbooks exist and carry a status line; their freshness is not checked |
| `scripts/check-product.py` | declared product trees exist, are nonempty and have no deny-listed names outside allowed/skipped paths |
| `scripts/check-commits.py` | checked subjects are conventional: HEAD by default, an explicit range optionally; merge subjects are exempt |
| `scripts/check-all.py` | all seven checkers above returned 0; it runs neither unit tests nor product tests |

Each checker is a small script with unit tests under `tests/`. The supplied CI
workflow runs those tests and `scripts/check-all.py` on pull requests and manual
dispatch (`.github/workflows/drift.yml`) when enabled. Requiring that result
before merge needs repository branch protection; this kit does not set it.
`init.sh` checks for uninitialized submodules and runs `check-all.py`, not the
unit tests. An empty `product.paths` skips the product scan; the commit check
skips a non-git tree or one without commits. Defaults, overrides and exclusions
are part of the evidence, not proof that omitted areas were checked.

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
