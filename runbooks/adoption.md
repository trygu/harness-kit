# Adopting the harness in a project

**Status:** current. How a project takes on the harness.

Steps 2–4 can be delegated: the paste-ready handoff in `README.md`
("Getting started") instructs the agent to run exactly these and report
back. The steps below state what must happen either way.

1. Clone the kit into a new harness repo, or copy the scaffold into an
   existing one. Set your git identity first (`git config user.name`,
   `git config user.email`): the checkers guard subjects, nothing
   guards authors, and a history stamped with a placeholder identity
   is one you end up rewriting.
2. Run `./init.sh`. It checks for uninitialized submodules, runs every
   checker, and flags leftover `FILL` markers in the core. Unit tests run
   separately: `python3 -m unittest discover -s tests`.
3. Fill section 5 of `AGENTS.md` from `templates/project-facts.md`. It
   starts with what the project is — name, what it does, stack — the one
   fact the agent cannot know and only you can supply; then the sources
   of truth, layout, build and release commands, and the definition of
   done. Delete the markers.
4. Wire code intelligence: `npm install -g gitnexus`, `gitnexus setup`, then
   index the repo — `runbooks/gitnexus.md`.
5. Drive it with a coding agent: it runs `scripts/check-all.py`, the harness
   unit tests and any declared product proof. opencode is recommended,
   Pi (pi.dev) suffices; any agent that reads `AGENTS.md` and runs shell
   commands will do (`README.md`, "Who runs the scripts"). The supplied CI
   workflow runs the harness checkers and unit tests on pull requests when
   enabled. Review the diff and evidence; green is not permission to publish.
6. As work finishes, archive it per `rules/lifecycle.md` and let the orphan and
   pointer checkers keep the tree honest.

## The superproject shape

The recommended topology keeps the code repo free of the harness: the
harness is its own repo, and each product is a git submodule (or a managed
clone) under it.

```
my-harness/           <- this scaffold: AGENTS.md, rules/, scripts/, CI
└── repos/<product>   <- git submodule; product code only, no AI artifacts
```

1. `scripts/add-product.py <url>` adds it under `repos/<product>` — it
   opts into the file transport git ≥ 2.38 blocks by default, for local
   paths only — or clone under `repos/` by hand. (README, troubleshooting.)
2. Declare it in harness.json: `product.paths`. `scripts/check-product.py`
   then scans for banned artifact names within the configured scope
   (`rules/product-clean.md`); a `.gitnexus/` index inside it stays a
   local, gitignored artifact (`runbooks/gitnexus.md`).
3. When the product moves, commit the updated submodule pointer in the
   harness repo: that commit is the snapshot — rules and product version
   together.
4. CI checks out with `submodules: recursive` so the product scan sees
   the product; `init.sh` fails loudly on uninitialized submodules.

The embedded shape — steps 1 to 6 above — works too, but then product and
harness share a tree, and there is no product boundary for the policy to
protect.

Do not add a checker until a project earns it. See `HARNESS.md` for the pattern.
