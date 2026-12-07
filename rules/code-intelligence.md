# Code intelligence

Consult the graph first for callers, execution flows and blast radius.
Its results are indexed evidence, not complete fact: dynamic calls and
unresolved types can leave gaps, even in a fresh index. Confirm ambiguous
or UNKNOWN results in source and tests; zero resolved callers is not proof
of no callers. Smaller models pay for guessed relationships, so the graph
is their scaffolding, not a substitute for verification.

- Before editing a symbol, know what it touches: `context`, `impact`.
- After editing, run the diff gate: `detect_changes` — the machine's blast
  radius before the reviewer's judgment.
- A stale index is a wrong answer: trust the freshness check, re-analyze
  when it warns.
- Install, wiring, refresh: `runbooks/gitnexus.md`. The index is local
  state — gitignored, never committed.
