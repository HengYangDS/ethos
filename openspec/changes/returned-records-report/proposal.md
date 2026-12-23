# Proposal

## Why

The Docs Registry says a record removed before the decision-record form comes back once the
repository's engine reads the four statuses, and that its index row says so in the meantime. The
engine has read them since 0.2.0-beta.16, yet the `decision-record-form` report accepts any index
row for a number without a file, so a record that is due to return is never named. ETHOS's own
index has seven such rows, and DDWG carried two past three release moves with an empty report.

## What Changes

- The `decision-record-form` report names each number that has no record file and whose index row
  says its record returns with the engine that reads its status. An engine that makes this report
  reads the four statuses, so every such row is due.
- The Docs Registry lists that case among what the paradigm reports.
- ETHOS's seven removed records return to `docs/decisions/`: DR-0001 to DR-0005, DR-0007 and
  DR-0008, each with the form's front matter, `restored_from` and the banner. Their index rows
  become linked rows.

**BREAKING**: none.

Out of scope: a report of a number that was reused for another decision (design D2 says why); any
change to what a record decided; the banner in ETHOS's other ended records, which carry it once
where the form asks for it under each section heading; records removed from other repositories,
which their own Changes return.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the `decision-record-form` obligation also names a record due to return.

## Impact

- `src/ethos/repository/paradigm/documents.py`: the index check reads each row's text.
- `src/ethos/application/proof/operation.py`: a comment states the reason that DR-0003 carried.
- `docs/governance/docs-registry.md`: the list of what the paradigm reports.
- `docs/decisions/`: seven returned records and the index.
- `tests/unit/repository/test_paradigm_document_forms.py` and `CHANGELOG.md`.
- A governed repository whose index still holds such a row gains one reported gap, which blocks
  nothing.
