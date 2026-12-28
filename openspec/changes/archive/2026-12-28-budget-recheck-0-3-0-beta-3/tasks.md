# Tasks

## 1. The review and its declaration

- [x] 1.1 Write `docs/decisions/dr-0059-budget-recheck-0-3-0-beta-3.md` with the readings at
      `dev` `ecb37f203`, the ceilings and recheck points kept, `reviewed_version` moved to
      0.3.0-beta.3, and the room the G-20 Changes have; add its row to
      `docs/decisions/README.md`; mark DR-0058 as updated by DR-0059. Done when
      `openspec validate --strict` passes on the Change and the documentation checks accept the
      decision records. Evidence: DR-0059, the README row and the DR-0058 `updated_by` mark in
      this commit; the Change validates strictly.
- [x] 1.2 Set `.config/checks/format-selection/policy.toml` `[source_budget] reviewed_version`
      to `"0.3.0-beta.3"`. Done when the source-budget gate on the lane tree reports
      `advisory_gaps []`. Evidence: the gate on the lane tree: verdict pass, `advisory_gaps []`,
      enforced product 94,580, tests 130,677, tools 8,831.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
