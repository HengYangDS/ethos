# Tasks

## 1. Fix the complete-scope reasons and the rule-set builder

- [x] 1.1 Keep the rule-derived `selection_reasons` of gates a rule selected in
      `matching_rule_gates` (`src/ethos/application/plan.py`); gates no rule selected report
      `complete_fallback`. Done when `test_unknown_consumer_rule_is_a_compile_gap` passes with
      `docs-registry` naming `custom.a` and its matched path. Evidence: committed at `84dfe974e`;
      the test asserts `docs-registry` keeps `{"rule": "custom.a", "kind": "path_match", "path":
"alpha/a.py"}` and the other full-proof gates report `complete_fallback`;
      `test_unmatched_changed_path_keeps_the_reason_of_a_matched_rule_gate` covers
      `complete_unmatched_paths` (`9e6ec395e`).
- [x] 1.2 Make `_rule_set_with_consumer_gaps` (`src/ethos/repository/policy/rules/compile.py`)
      pure and keep consumer gaps when `RuleSet` validation fails. Done when
      `test_a_rule_identity_conflict_keeps_the_consumer_gaps` passes. Evidence: committed at
      `84dfe974e`; the helper returns `(rule_set, gaps)` and takes no gap list; the test asserts
      `rule_identity_conflict:custom.docs` and `unknown_rule_consumes:custom.docs:custom.missing`.
- [x] 1.3 Record the di-effect feedback items 1, 2, 3 and 5 in `defects/`. Done when each entry
      names the gap, the cause and the workaround. Evidence: committed at `fd24b2fc9`:
      `docs-decision-execution-content-false-positives.md`,
      `docs-index-ceiling-has-no-official-expansion.md`,
      `lane-format-paths-takes-one-path.md`,
      `no-official-amend-or-reset-for-work-lane-commit.md`.
- [x] 1.4 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding. Evidence: `csg-pc1` passed at `9e6ec395e` (tree `2bfe32a8c0cf`; 56 of 582 test
      files, 655 passed, 1 skipped, 140.01 s, 0 findings, 03:15:07).

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
