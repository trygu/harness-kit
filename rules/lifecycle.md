# Lifecycle

Finished work leaves the live tree. A doc rots when the only rule says "move
things here" and nothing says how an entry is shaped, where it lands, or what
stays in sync.

- Summarize a finished investigation or plan into an `ARCHIVE.md` entry and
  delete the file. Git history keeps the full text.
- `ARCHIVE.md` is append-only. Entries are `## Title (YYYY-MM-DD)`, added at the
  end. Corrections are new entries, never rewrites.
- Its index is generated: run `scripts/archive-index.py`, never hand-edit.
- Runbooks carry a status line (`scripts/check-status.py`). A doc nothing
  references and no one maintains is stale by definition
  (`scripts/check-orphans.py`).
