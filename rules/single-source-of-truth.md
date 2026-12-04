# Single source of truth

One source of truth per concern. The core never duplicates it, it only says
where it is.

- Name the owner of each concern in the project map (`AGENTS.md` section 5).
- Duplication is drift waiting to happen: two copies diverge silently.
- A pointer to a missing file is a dangling reference. `scripts/check-pointers.py`
  fails the build on one.
- The reference graph is the health metric: a doc's value is the referrers that
  point at it. `scripts/check-orphans.py` flags the ones with none.
