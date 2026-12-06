# TDD

Tests specify; code answers. A test written after the implementation echoes
the builder's choices and passes whatever the code does — that is how
tautology is born. A test written first states the contract: what passes,
what fails, and why, while the contract is still the only thing on the page.

- Red, then green: write the failing test, watch it fail for the right
  reason — a failed assertion, not a crash — then make it pass.
- A test never seen failing proves nothing: every checker's tests include
  the fixture that must fail, not only the clean input.
- The floor is mechanical: `scripts/check-tdd.py` fails the build when a
  checker ships without a test. The ordering itself cannot be checked
  retroactively; fresh-context review is its backstop.