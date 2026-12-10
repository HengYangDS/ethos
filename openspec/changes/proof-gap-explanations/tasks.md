# Tasks

## 1. The detail and the repair

- [x] 1.1 Split `quality_obligation_gaps` into the gap list and `quality_obligation_detail`, and see `tests/unit/repository/policy/test_gate_policy.py` pass, including the new case that names the unclaimed subject.
- [x] 1.2 Carry the detail in a proof refused for a quality obligation, as `data.quality_obligation_detail`, and see `tests/unit/admission/control/` and `tests/unit/gates/` pass.
- [x] 1.3 Name the detail field and the evidence that must measure the unclaimed subjects in the remediation row for `quality_obligation_unproven:<axis>`, and see `tests/unit/repository/policy/` pass.
- [x] 1.4 Carry `openspec_lifecycle` and `changed_paths` in a blocked proof's data where it reached its gates.
- [x] 1.5 Bound each axis's detail to counts and five example subjects, and see the refusal's `data` keep it inline instead of the budget moving it to a side payload.

## 2. Validation

- [x] 2.1 Run `ruff check --ignore-noqa` and `ruff format --check` under `.config/checks/ruff/ruff.toml` on every changed file, and see both pass.
- [x] 2.2 Run `openspec validate proof-gap-explanations --strict` and see it pass.

## 3. Review and proof

- [ ] 3.1 (running: 2026-12-11, fresh reviewer) Have the whole change read by a reviewer that has not seen it, and answer each finding in code or in this design.
- [ ] 3.2 Prove the lane head with `ethos prove --execute --full --json` and see `verdict` `pass`.
