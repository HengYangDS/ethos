# Tasks

## 1. Repair

- [x] 1.1 Move the running-product rule from `gate_policy.py` to `repository/release/identity.py` and read it from the gate policy, and see the gate policy tests pass.
- [x] 1.2 Select the governing format policy at each of its five readers and see a regression pass that runs them on a product tree against a separate shipped copy, while an adopter's policy with another table is still refused with `format_selection_increment_invalid`, in `tests/unit/adapters/gates/test_own_product_policy.py`.
- [x] 1.3 Name the policy path in the source-budget reader through the format policy's constant and see `tests/unit/domain/source_budget/` pass.
- [x] 1.4 Run `openspec validate own-product-format-policy --strict` and see it pass.

## 2. Review and proof

- [ ] 2.1 Have the whole change read by a reviewer that has not seen it, and answer each finding in code or in this design.
- [ ] 2.2 Prove the lane head with `ethos prove --execute --full --json` and see `verdict` `pass`.

## Workflow follow-up

- After the landing and the accepted root's `hook install`, run the installed runtime's `markdown-lint` and `source-format` gates and `ethos lane format --check` on the accepted root and see each pass.
