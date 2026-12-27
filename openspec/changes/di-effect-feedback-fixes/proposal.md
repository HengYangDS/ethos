# Proposal

## Why

Two di-effect feedback items from 2026-12-27 (recorded in `defects/` by the landed Change
`change-scope-gates-followup`) name product behavior that blocks an ordinary lane:

- `ethos lane format --paths a b` refuses the second path as an unused token
  (`defects/lane-format-paths-takes-one-path.md`), so formatting several files costs one call
  each.
- `docs_decision_execution_content` refuses a decision record whose rationale holds an ambiguous
  code span (a backticked log line) or prose with a spaced hyphen or a quoted path
  (`defects/docs-decision-execution-content-false-positives.md`), contrary to the requirement
  "Rationale remains distinct from an execution procedure", which keeps ordinary prose valid and
  preserves unresolved invocation ambiguity.

## What Changes

- A tuple-valued option consumes several values in one occurrence: `--paths a b` equals
  `--paths a --paths b` for every command whose request field is a tuple (`lane format`,
  `lane prewrite`, `publish --ref`, `prove --gate` and the rest).
- `docs_decision_execution_content` refuses only a confident invocation:
  - an option flag is a token shaped like `-x` or `--name`, not a bare `-` or a number;
  - a path operand is a token without whitespace, so a quoted phrase with a slash is not a
    path operand;
  - a code span whose `command_invocation` is unresolved (`None`) is not a violation, as
    prose already was not.
- The two `defects/` entries move to `state: "closed"` with the closing paragraph naming this
  Change.

No requirement changes: the requirement already says ordinary prose stays valid and unresolved
ambiguity is preserved.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- `src/ethos/surface/cli/catalog.py`, `src/ethos/repository/policy/references/commands.py`,
  `src/ethos/repository/registry/docs/decisions.py`.
- Tests for the CLI parameter builder, `command_invocation` and the decision record rule.
- `defects/lane-format-paths-takes-one-path.md`,
  `defects/docs-decision-execution-content-false-positives.md`.
- Out of scope: `defects/no-official-amend-or-reset-for-work-lane-commit.md` (item 5): the
  refusal di-effect met is the work-lane lease-bound ref admission, which requires the declaring
  actor to name the Lease holder; whether ETHOS should offer an official amend or reset is a
  separate design question.
