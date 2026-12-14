# Decision Record Lifecycle: Mark the Superseded Records

## Why

The decision form has had four statuses since `decision-record-statuses` landed on 2026-12-14, and
a superseded record must say so in its front matter, its banner and the index. Today every record
still reads `accepted`, including the eleven whose `relations.updated_by` already names the record
that replaced them, so a reader cannot tell a ruling in force from one that a later record carries.

## What Changes

- For each decision record whose `relations.updated_by` names a successor: `decision_status:
  superseded`, `relations.superseded_by` naming that successor, and the banner the form requires
  under the title.
- The decisions index reads each of those rows as `Superseded by DR-MMMM`.
- No record leaves the tree and no body is rewritten; DR-0031 keeps that ruling.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The form, the statuses and the banner are already required by the docs registry; this change
marks records under that requirement, so `skip_specs: true` declares the opt-out.

## Impact

- `docs/decisions/`: the records that name a successor, and `README.md`'s status column.
- No code, no specification, no check changes.
