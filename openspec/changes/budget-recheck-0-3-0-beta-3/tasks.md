# Tasks

## 1. The review and its declaration

- [ ] 1.1 Write `docs/decisions/dr-0059-budget-recheck-0-3-0-beta-3.md` with the readings at
      `dev` `ecb37f203`, the ceilings and recheck points kept, `reviewed_version` moved to
      0.3.0-beta.3, and the room the G-20 Changes have; add its row to
      `docs/decisions/README.md`; mark DR-0058 as updated by DR-0059. Done when
      `openspec validate --strict` passes on the Change and the documentation checks accept the
      decision records.
- [ ] 1.2 Set `.config/checks/format-selection/policy.toml` `[source_budget] reviewed_version`
      to `"0.3.0-beta.3"`. Done when the source-budget gate on the lane tree reports
      `advisory_gaps []`.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
