# Tasks

## 1. The review and its declaration

- [x] 1.1 Write `docs/decisions/dr-0060-product-budget-step-100.md` with the readings at
      `dev` `80df1fc9c`, the removal read, the product ceiling moved to 100,000 and the
      recheck point to 97,300; add its row to `docs/decisions/README.md`; mark DR-0047 and
      DR-0059 as updated by DR-0060. Done when `openspec validate --strict` passes on the
      Change and the documentation checks accept the decision records. Evidence: DR-0060, the
      README row and the `updated_by` marks in this commit; the Change validates strictly.
- [x] 1.2 Set `.config/checks/format-selection/policy.toml` `[source_budget]`
      `terminal.python_product` to 100000 and `recheck.python_product` to 97300. Done when the
      source-budget gate on the lane tree reports `advisory_gaps []` and terminal
      `python_product` 100000. Evidence: the gate on the lane tree: verdict pass,
      `advisory_gaps []`, terminal `python_product` 100000, enforced product 94,580.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
- `quality-gate-tightening` 2.2 then lands in full scope in its own lane.
