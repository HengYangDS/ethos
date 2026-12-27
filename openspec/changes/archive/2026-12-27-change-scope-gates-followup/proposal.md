# Proposal

## Why

The review of the landed Change `change-scope-gates` (record `review-39b429199-f3eb1b744`, findings
3 and 4, confirmed) and 统筹规划's decision of 2026-12-26 17:03:

- In a complete scope `matching_rule_gates` (`src/ethos/application/plan.py`) replaces every gate's
  `selection_reasons` with `complete_fallback`, discarding the rule-derived reasons of gates a rule
  did select. The accepted requirement "Changed-scope plan explains each selected gate" says only
  each gate that no rule selected directly reports the fallback, and design decision 3 says a
  reader can tell a matched gate from a fallback-only one.
- `_rule_set_with_consumer_gaps` (`src/ethos/repository/policy/rules/compile.py`) mutates the
  caller's `compile_gaps` list and drops the consumer gaps when `RuleSet` validation fails.

The same lane records five di-effect feedback items from 2026-12-27 as `defects/` entries; item 4
(archive-change returns `proof_not_proven` after the archive commit, the expected
`pending_verification` state) is intended behavior and is not changed here.

## What Changes

- `matching_rule_gates`: a gate a rule selected keeps its rule-derived reasons in a complete
  scope; gates no rule selected report `complete_fallback`.
- `_rule_set_with_consumer_gaps` returns `(rule_set, gaps)`, mutates nothing, and computes consumer
  gaps from its input rules so a `RuleSet` validation failure keeps them.
- Two tests: `test_unknown_consumer_rule_is_a_compile_gap` asserts the rule-derived reason of
  `docs-registry` and the fallback for the other gates; a new test
  `test_a_rule_identity_conflict_keeps_the_consumer_gaps` asserts the consumer gap survives a rule
  identity conflict.
- `defects/` entries for the di-effect feedback items 1, 2, 3 and 5.
- No requirement changes: the requirement already says what the fix restores; `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- `src/ethos/application/plan.py`, `src/ethos/repository/policy/rules/compile.py`.
- `tests/unit/kernel/rules/selection/test_gate_selection.py`,
  `tests/unit/kernel/rules/test_rule_contracts.py`.
- `defects/`.
