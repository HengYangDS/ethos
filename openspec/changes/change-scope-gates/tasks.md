# Tasks

## 1. Rule contract and compiler

- [x] 1.1 Add optional `consumes_rules` to the rule contract and compile validation. Done when a
      rule without it compiles as an empty tuple, and a rule naming an absent rule id produces a
      deterministic compilation gap naming the declaration.
- [x] 1.2 Add `consumes_rules` to `system/schemas/kernel/rule.schema.json` beside the existing
      rule fields. Done when a configured rule with the field passes schema validation and one
      with an unknown field still fails.
- [x] 1.3 Extend the baseline and repository rule examples and docs that declare rule fields.
      Done when the rule reference names `consumes_rules`, its default and its one meaning.
- [x] 1.4 Resolve every rule's required gates against the repository's declared gate set and
      treat an id absent from it as a compilation gap. Done when a rule with a declared non-starter
      gate selects it and a rule with an unknown gate yields the gap, with no gate skipped.

## 2. Closed selection and closure

- [x] 2.1 Expose the repository's full proof gate set from the compiled gate policy and proof-set
      declaration and select it whenever an observed changed path matches no active rule. Done
      when a test with one unmatched path selects the exact gate set a full proof plans and names
      that path.
- [x] 2.2 Select the complete gate set whenever the resolved rule set has a compilation gap.
      Done when a test with a rule gap refuses a narrowed selection and names the gap.
- [x] 2.3 Add transitive closure over `consumes_rules` with cycle termination. Done when tests
      cover a direct consumer, two hops and a cycle, each rule selected once.
- [x] 2.4 Keep an empty changed scope as the existing no-op. Done when a clean repository still
      selects zero gates and is not reported as the complete set.

## 3. Plan report

- [x] 3.1 Carry per-gate selection reasons and the scope state (`empty`, `narrowed`,
      `complete_unmatched_paths`, `complete_rule_gaps`) in `ethos plan --changed --json`. Done
      when a narrowed plan names each gate's rule and path match or consumer edge, a complete
      plan names the unmatched paths or gaps and marks fallback gates, and a zero-change run
      reports `empty`.
- [x] 3.2 Update the command reference for `ethos plan --changed`. Done when the documented
      fields equal the emitted JSON field names in a test.

## 4. Verification

- [ ] 4.1 Run the focused selection tests and the repository proof for the changed files. Done
      when they pass with no new required gaps.

## Workflow follow-up

- Read-only shadow comparison against archify's `scripts/ci-scope.mjs` over ten recently merged
  pull requests, checking that ETHOS selects a superset of archify's gates and reporting each
  difference. Archify's working tree and the script are not modified.
