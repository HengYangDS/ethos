# Proposal

## Why

The decision-record form in [`docs-registry`](../../../../docs/governance/docs-registry.md) gives a
record four statuses: accepted, superseded, deprecated and rejected
([DR-0031](../../../../docs/decisions/dr-0031-decision-record-form.md)). The engine still refuses every
status but `accepted`, so a superseded record cannot say so in its status, a rejected ruling cannot
be kept, and the records whose successor already exists stay marked as if in force. The form's
section "Until an engine reads the four statuses" waits for this Change.

## What Changes

- The documentation paradigm declares the decision statuses once: each status, whether a record
  with it is in force, and the relation it requires. The validator reads that declaration instead
  of comparing with the literal `accepted`.
- A record whose status is not declared is refused as today. A `superseded` record must name its
  successor in `superseded_by`.
- The five sections bind a record in force (`accepted` or `rejected`). A record that no longer
  governs (`superseded` or `deprecated`) keeps the sections it was written in. The name, the
  identity, the title and the rule against execution content bind every record, and `state` stays
  `canonical`.
- Nothing that passes today is refused: every record that passes is `accepted` with its five
  sections, and the widened validator passes it unchanged. The freeze from `0.2.0-beta.11` to
  0.2.0 admits a change that refuses nothing new.

Not in this Change: a check of the banner, of a relation's reverse side or of the index's rows,
and an index written by the product. Each enters later as a report before it refuses.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the requirement "Minimal Decision Rationale Preservation" admits the
  four statuses and binds the five sections to a record in force.

## Impact

- `src/ethos/contracts/paradigm/paradigm.toml` and its declaration model gain the status rows.
- `src/ethos/repository/registry/docs/decisions.py` reads them.
- The decision-identity tests gain the cases of each status.
- A repository that writes a status other than `accepted` needs this engine or a later one, which
  the form already states.
