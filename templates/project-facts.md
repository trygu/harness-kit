# Project facts

<!-- FILL: copy the block below into AGENTS.md section 5, then delete both this
marker and the one in AGENTS.md. Replace the angle brackets with real values. -->

## Sources of truth

- <concern>: <path or doc that owns it>
- Legacy behavior: <path>
- Target architecture: <path>

## Layout

- <repo or dir>: <what it holds>

## Build and test

- <command>: <what it does>

## Definition of done

- Done is proven by: <command whose green ends the agent loop>

## Release

- <flow>: <one line, pointer to the runbook or skill that owns it>

## Checker configuration

- The checkers read project facts from harness.json at the repo root
  (schema: HARNESS.md). Declare what this project bends: budget exclusions,
  pointer skip prefixes, orphan scan scope, runbook list.
