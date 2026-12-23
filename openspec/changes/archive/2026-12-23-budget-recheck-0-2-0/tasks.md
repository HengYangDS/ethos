# Tasks

## 1. The review and its declaration

- [x] 1.1 Write `docs/decisions/dr-0054-budget-review-0-2-0.md` with the readings at `4521849e0`,
      the ceilings kept and the reviewed version moved to 0.2.0; add its row to
      `docs/decisions/README.md`; add `updated_by: DR-0054` and one mark to DR-0047. Done when
      `openspec validate --strict` passes on the Change and the repository's documentation checks
      accept the decision records. OpenSpec validation and the
      architecture tests pass.
- [x] 1.2 Set `.config/checks/format-selection/policy.toml` `[source_budget] reviewed_version` to
      `"0.2.0"`. Done when `ethos prove --gate source-budget --host --execute --json` at the lane
      head reports `advisory_gaps []`. It does.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
