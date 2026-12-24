# Tasks

## 1. The review and its declaration

- [x] 1.1 Write `docs/decisions/dr-0055-budget-review-0-3-0.md` with the readings at `dev`
      `03961ef13` and at the lane `history-rebuild-apply` head `61334b8da`, the ceilings kept,
      the recheck points moved and the reviewed version moved to 0.3.0-beta.1; add its row to
      `docs/decisions/README.md`; mark DR-0047 and DR-0054 as updated by DR-0055. Done when
      `openspec validate --strict` passes on the Change and the documentation checks accept the
      decision records.
- [x] 1.2 Set `.config/checks/format-selection/policy.toml` `[source_budget] recheck` to
      `{ python_product = 94500, python_tests = 129900 }` and `reviewed_version` to
      `"0.3.0-beta.1"`. Done when the source-budget gate on the lane tree reports
      `advisory_gaps []`.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
