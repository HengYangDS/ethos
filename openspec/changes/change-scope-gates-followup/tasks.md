# Tasks

## 1. Fix the complete-scope reasons and the rule-set builder

- [ ] 1.1 Keep the rule-derived `selection_reasons` of gates a rule selected in
      `matching_rule_gates` (`src/ethos/application/plan.py`); gates no rule selected report
      `complete_fallback`. Done when `test_unknown_consumer_rule_is_a_compile_gap` passes with
      `docs-registry` naming `custom.a` and its matched path.
- [ ] 1.2 Make `_rule_set_with_consumer_gaps` (`src/ethos/repository/policy/rules/compile.py`)
      pure and keep consumer gaps when `RuleSet` validation fails. Done when
      `test_a_rule_identity_conflict_keeps_the_consumer_gaps` passes.
- [ ] 1.3 Record the di-effect feedback items 1, 2, 3 and 5 in `defects/`. Done when each entry
      names the gap, the cause and the workaround.
- [ ] 1.4 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
