# One-way doors

Decisions come in two kinds. Two-way doors — undoable with a command you
can still run — get walked through fast, no ceremony. One-way doors get
named before anyone walks through them, and only a human opens them.

- One-way: rewriting or force-pushing shared history, pushing, publishing
  (packages, releases, deploys), data or schema migrations, dropping a
  public API, changing a license, exposing a secret, deleting anything
  you cannot reconstruct.
- The test: one command you know undoes it — two-way. You would have to
  guess, or the undo itself destroys — one-way.
- Name the door before acting: what cannot be undone, the cheapest
  reversible alternative, then wait for an explicit yes. Confidence is
  not consent.
- Local, unpushed work is two-way: commits, branches, and worktrees are
  cheap to redo. Once pushed or published, the door has swung shut.