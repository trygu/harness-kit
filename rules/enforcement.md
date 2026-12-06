# Enforcement

A rule alone is aspirational. The enforcement ladder turns a rule into a
guarantee: rule, script, test, CI, every rung required. The writing order
is set by `rules/tdd.md`: the failing test comes before the script.

- State the concern in a `rules/` file.
- Implement a checker in `scripts/` with a pure function, a `main()` returning an
  exit code, and a `--check` mode where it can mutate.
- Cover it with a unit test in `tests/` using a temporary fixture.
- Wire it into `scripts/check-all.py` and into CI.
- Dogfood: the harness must pass its own checkers. If it violates its own rules
  it loses authority.
