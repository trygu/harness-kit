# Agent roles

Agents are bounded by their domain. A role that wanders everywhere
carries everything and guesses most of it; a role bounded by a domain
carries only what its work needs — which is also what lets a small
local model drive it. This is the context budget
(`rules/context-budget.md`) applied to agents instead of docs, and it
is how the harness gets enforced: every role's scope is narrow enough
that its checks and proofs actually run.

- Some roles wander by design — the architect designs, decides, and
  points at sources of truth — but the architect does not code: coding
  is a domain of its own. A language app has a Linguist who owns
  wording and grammar; test experts own the suite. Name each role by
  what it owns, what it must not touch, and the command that proves it
  done. A role you cannot bound is two roles.
- The wiring is checkable, so it is checked: roles are declared in
  harness.json (name, agent launcher, canonical skill), and
  `scripts/check-roles.py` fails a missing launcher, an undescribed
  skill, or a launcher that does not route to its exact skill. The
  launcher skeleton is `templates/agent-role.md`. What the check proves
  is wiring — the launcher exists and routes — not that the permissions
  inside it hold the boundary; enforcing *what a role may do* is the
  tool's job and review's, not the checker's.
- Bound the role mechanically where the tool allows it: deny the
  actions it must never take. An auditor denies edit, shell and
  subagent outright; an architect allows only its own record and
  read-only git. Domain detail lives in the canonical skill, never in
  the launcher.
- Reviews are receipts — revision, observations, findings, unchecked
  areas. A name is not an acceptance verdict, and a passing command is
  not approval. Use the relevant reviewer; no ceremony for small
  changes.
- Role definitions and their artifacts live in the harness
  superproject, never in the product (`rules/product-clean.md`).