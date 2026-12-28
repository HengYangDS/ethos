# Tasks

## 1. Fix the option, the invocation shape and the code-span threshold

- [x] 1.1 In `_parameter` (`src/ethos/surface/cli/catalog.py`), set `consume_multiple=True` for a
      tuple-typed field. Done when a test shows `lane format --paths a b --check` parses both
      paths as well as the repeated form. Evidence: committed at `48205a29e`;
      `test_a_tuple_option_takes_several_values_in_one_occurrence` in
      `tests/unit/cli/test_catalog_commands.py`.
- [x] 1.2 Narrow `_invocation_shape` (`src/ethos/repository/policy/references/commands.py`) so a
      bare `-` or a number after the dash is ambiguous, and a path operand has no whitespace.
      Done when `command_invocation` returns `None` for a spaced prose hyphen and for a quoted
      phrase with a slash, and keeps `True` for a real option and a real path operand.
      Evidence: committed at `48205a29e`; the parametrized cases in
      `tests/unit/repository/policy/test_reference_commands_public_boundaries.py`.
- [x] 1.3 Flag a code span in `_execution_violation`
      (`src/ethos/repository/registry/docs/decisions.py`) only when `command_invocation` is
      `True`. Done when a decision record with a backticked log line passes and one with a
      backticked command still blocks. Evidence: committed at `48205a29e`;
      `test_decision_rationale_refuses_only_a_confident_invocation` in
      `tests/unit/governance/validation/test_decision_identity.py`.
- [x] 1.4 Close `defects/lane-format-paths-takes-one-path.md` and
      `defects/docs-decision-execution-content-false-positives.md` with `state: "closed"` and a
      closing paragraph naming this Change. Evidence: committed at `48205a29e`.
- [x] 1.5 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding. Evidence: `deif-pc2` passed at `d8abf3b5a` (tree `d976695c21f2`; 428 of 582 test
      files, 8333 passed, 1 skipped, 2079.83 s, 0 findings; admitted 10:39:04, released 11:17:11).

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
- The landing waits for the beta.3 release freeze (统筹规划, 2026-12-28 06:33) to be lifted.
