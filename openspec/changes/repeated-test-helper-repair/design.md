# Design

## Context

See proposal.md - Why. The check at `tests/architecture/test_parallel_implementations.py` groups
every function under `src`, `tools` and `tests` by the shape of its body, after renaming the names
it binds, and refuses a group with more than one place. Two helpers of the lane copy a body that
already has a home, so the check needs those two bodies to have one place each.

DR-0045 (`docs/decisions/dr-0045-test-budget-step-130.md`) names this Change: "its Changes are
archived except `repeated-test-helper-repair`, whose commit `de24f1845` is already inside the
measured tree." That decision moves the test ceiling from 125,000 to 130,000 line-equivalents on
that tree; it changes no decision here.

`tests/support/lifecycle_cases.py` is the module the lease tests already share: it holds
`takeover_request`, `strict_lease`, `observe_session` and `BINDING`, and both copying files already
import from it. The fix adds to that module rather than creating a new one.

## Goals / Non-Goals

- Goal: one place for each of the two bodies, and the check passes on the lane head.
- Goal: the two tests keep asserting exactly what they assert now, including the store message
  that the refusal drops.
- Non-Goal: any product change, any requirement, or any widening of the architecture check's rule.

## Decisions

1. **The shared homes are `tests/support/lifecycle_cases.py`, not a new support module.** Every
   lease test can import it today, and the module already wraps `takeover_request`. A second
   support module would split one test-support surface in two for two helpers.
   - Alternative: keep one copy in one of the two test files and import across test files. Test
     files are units of a test run, not libraries; a test that imports another test module breaks
     a single-file run and makes the importing test depend on the other file's fixtures.
2. **The takeover helper takes the case target as its own constant.** Both copies fixed
   `TARGET = "agent:test:case:target"`. The shared helper carries that constant once, so a file
   that needs the same identity for an assertion imports the constant instead of repeating the
   string; a file that passes another target still calls `takeover_request` directly.
3. **The store failure is one function that raises, used through `monkeypatch.setattr`.** The two
   tests replace a different callable each, so the helper is the failing substitute, not a patch
   wrapper. Its docstring states why the message carries a path: the refusal must drop it.
   - Alternative: a fixture that patches both targets. It would hide which callable a test
     replaces, and the check refuses the same body only where the body repeats; a fixture with a
     different body would pass but leave the tests less readable.

## Risks / Trade-offs

- [A shared helper drifts from what a test needed] -> The helper is the exact body both tests
  already had; neither test changes its assertions, so a drift would show as a failing lease test.
- [The refactor hides that the architecture check caught this] -> The proposal records the check's
  output on the lane head and on `dev`, and the task that closes this Change re-runs the check.
