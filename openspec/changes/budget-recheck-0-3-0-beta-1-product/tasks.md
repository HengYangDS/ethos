# Tasks

## 1. The review and its declaration

- [x] 1.1 Write `docs/decisions/dr-0058-budget-recheck-0-3-0-beta-1-product.md` with the
      readings at `dev` `d9f3e581e`, the ceilings kept, the reviewed version kept and the
      product recheck point moved to 94,750; add its row to `docs/decisions/README.md`; mark
      DR-0047 and DR-0056 as updated by DR-0058. Done when `openspec validate --strict` passes
      on the Change and the documentation checks accept the decision records.
- [x] 1.2 Set `.config/checks/format-selection/policy.toml` `[source_budget] recheck` to
      `{ python_product = 94750, python_tests = 133000 }`. Done when the source-budget gate on
      the lane tree reports `advisory_gaps []`.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
