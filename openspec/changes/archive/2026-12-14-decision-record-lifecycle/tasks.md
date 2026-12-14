# Tasks: Decision Record Lifecycle

## 1. Read the list before marking

- [x] 1.1 Read the plan's 14 (2026-12-09) against today's tree: list every record whose
  `relations.updated_by` names a successor, and write into `design.md` which three the count lost
  and why. Verify: the list names each record and its direct successor, and every entry is checked
  against that record's own front matter.
- [x] 1.2 For each record in the list: `decision_status: superseded`, `relations.superseded_by`
  naming the successor, and the banner the form requires under the title, dated by the successor's
  own `date`. Verify: every marked file carries all three, and `openspec validate` reports no gap
  for the change.

## 2. The index and the checks

- [x] 2.1 Update `docs/decisions/README.md`: every marked record's row reads `Superseded by
  DR-MMMM` and links its successor. Verify: no marked record's row still reads `Accepted, updated
  by`.
- [x] 2.2 Run the repository's documentation check and the lane's precheck. Verify: 0 findings, and
  the precheck stamp names the lane's tree.

## 3. Change bookkeeping

- [x] 3.1 Set `skip_specs: true` in this change's `.openspec.yaml` and pass `openspec validate
  decision-record-lifecycle --strict`. Verify: the command exits 0.
