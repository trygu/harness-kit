# Adopting the harness in a project

**Status:** current. How a project takes on the harness.

1. Create the repo from this template, or copy the scaffold into an existing one.
2. Run `./init.sh`. It validates the layout, runs every checker, and flags any
   leftover `FILL` markers in the core.
3. Fill section 5 of `AGENTS.md` from `templates/project-facts.md`: declare the
   sources of truth, layout, build and release commands, and the definition of
   done. Delete the markers.
4. Wire code intelligence: `npm install -g gitnexus`, `gitnexus setup`, then
   index the repo — `runbooks/gitnexus.md`.
5. Keep `scripts/check-all.py` green. CI runs it on every pull request.
6. As work finishes, archive it per `rules/lifecycle.md` and let the orphan and
   pointer checkers keep the tree honest.

Do not add a checker until a project earns it. See `HARNESS.md` for the pattern.
