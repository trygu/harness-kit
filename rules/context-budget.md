# Context budget

The always-loaded core file is the model's working memory. Its cost is what it
forces into context at once, so it stays small: rules and pointers, not
knowledge.

- Keep the core under the line budget enforced by `scripts/check-budget.py`.
- The budget counts handwritten lines: generated blocks declared in
  harness.json (budget.exclude_blocks) are excluded.
- Never inline a mechanic that has a source of truth elsewhere. Point at it.
- If a rule grows past a few lines, move it to `rules/` and leave a pointer.
- Measure redundancy, not just length: a duplicated rule costs attention twice.
