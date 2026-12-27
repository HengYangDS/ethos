# Design

## Context

See the [proposal](proposal.md). Read at the lane base `4138bfe59`:

- `matching_rule_gates` (`src/ethos/application/plan.py:397-424`) computes `required_gates` with
  their rule-derived `selection_reasons`, then for `complete_*` scopes replaces the list with
  `full_gates`, every gate marked `[{"kind": "complete_fallback"}]`.
- `_rule_set_with_consumer_gaps(profile_stack, rules, compile_gaps)`
  (`src/ethos/repository/policy/rules/compile.py:211-232`) appends validation errors and consumer
  gaps to the caller's list and, on a `RuleSet` validation failure, builds an empty rule set, so
  the consumer gaps are computed from no rules.
- The requirement "Changed-scope plan explains each selected gate"
  (`openspec/specs/command-plane/spec.md:2305`) and the archived `change-scope-gates` design
  decision 3 state the intended reasons.

## Goals / Non-Goals

Goals:

- A gate a rule selected keeps its rule-derived reasons in a complete scope; only gates no rule
  selected report the complete-gate fallback.
- The rule-set builder has no side effects on its caller and keeps consumer gaps on a validation
  failure.

Non-Goals:

- Changing the complete gate set, the scope states, or the `complete_fallback` sentinel.
- Changing `archive-change --apply`'s `pending_verification` result (di-effect item 4: intended).

## Decisions

**D1. Keep reasons by gate id.** In a complete scope the selected gates map to their reasons by
id; each gate of the full proof gate set takes its selected reasons when present and the fallback
sentinel otherwise. The gate order stays the full proof's order.

**D2. Return the gaps.** `_rule_set_with_consumer_gaps` returns the rule set and its gaps and
takes no gap list. Consumer gaps are computed from the input rules, so a rule set rejected for a
conflicting identity still names them.

## Risks / Trade-offs

- None: the narrowed path is untouched, and a complete scope with no matched rule reports every
  gate as fallback exactly as before.

## Migration Plan

One lane: the two fixes, the tests and the defect entries, then the normal landing. Rollback is
the revert of the commit.

## Open Questions

None.
