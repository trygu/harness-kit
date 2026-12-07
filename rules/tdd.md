# TDD

Tests specify; code answers. A test written after the implementation echoes
the builder's choices and passes whatever the code does — that is how
tautology is born. A test written first states the contract: what passes,
what fails, and why, while the contract is still the only thing on the page.

- Red, then green: write the failing test, watch it fail for the right
  reason — a failed assertion, not a crash — then make it pass.
- A test never seen failing proves nothing: every checker's tests include
  the fixture that must fail, not only the clean input.
- Every checker ships with a test. The pairing is held by review, not by
  a checker of its own: one whose only job is to verify that test files
  exist would itself need a test, and then a test for that. The ordering
  cannot be checked retroactively either; fresh-context review is the
  backstop for both.