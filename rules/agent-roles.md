# Agent roles

Agents are bounded by their domain. A role that wanders everywhere
carries everything and guesses most of it; a role bounded by a domain
carries only what its work needs — which is also what lets a small
local model drive it. This is the context budget
(`rules/context-budget.md`) applied to agents instead of docs, and it
is how the harness gets enforced: every role's scope is narrow enough
that its checks and proofs actually run.

- Some roles wander by design — the architect designs, decides, and
  points at sources of truth. The architect does not code: coding is a
  domain of its own, with a role of its own.
- A language app has a Linguist who owns wording, grammar, and
  localization decisions, and test experts who own the test suite.
  Name each role by what it owns, what it must not touch, and the
  command that proves it done. A role you cannot bound is two roles.
- The builder is not the grader. Tests specify, code answers
  (`rules/tdd.md`); proof, not appearance, closes work
  (`rules/done.md`). Role separation makes that structural instead of
  aspirational.
- Role definitions and their artifacts live in the harness
  superproject, never in the product (`rules/product-clean.md`).