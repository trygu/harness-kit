# Code intelligence

The graph answers before the grep guesses. Structure inferred from text is
a hypothesis; structure read from a code knowledge graph is resolved fact —
callers, execution flows, blast radius. Smaller models pay for every
guessed relationship, so the graph is their scaffolding, not a luxury.

- Before editing a symbol, know what it touches: `context`, `impact`.
- After editing, run the diff gate: `detect_changes` — the machine's blast
  radius before the reviewer's judgment.
- A stale index is a wrong answer: trust the freshness check, re-analyze
  when it warns.
- Install, wiring, refresh: `runbooks/gitnexus.md`. The index is local
  state — gitignored, never committed.