# Proposal

## Why

The 0.2.0 gate reads 21 rows left of 42 on 2026-12-07, against the line of 15 that the 12-05 slip
set for the 12-12 release. `beta.14` took that release on 12-07, so this is the second tag day over
its line, and DR-0029 binds the second such day to a scope cut by a successor record while
forbidding a third date. Ten of the 21 rows have no Change, no study and no size; at the measured
pace they cannot be done before the frozen beta of 2026-12-26, and leaving them in the gate would
make that day fiction — the fault the rule exists to prevent.

## What Changes

- DR-0040 records the cut: ten named rows leave the 0.2.0 gate for 0.3.0, each with the part it
  states, the requirement it serves and what 0.2.0 lacks without it.
- Eleven rows stay: the eight that have a Change or a landed first slice, and three whose remaining
  work is documentation that DR-0026's requirement text already states.
- The 12-05 removal of `status-names-the-way-in` is written into a record for the first time, as
  DR-0029's "a row that leaves is a line of a successor record" requires.
- The freeze stays 2026-12-26 and no fourth date is written.

Not breaking: the gate's row list is read by this repository's own release process, and no governed
repository pins it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The gate's row list is owned by the decisions in `docs/decisions`, not by a specification, so
`skip_specs: true` applies.

## Impact

`docs/decisions/dr-0040-scope-cut-to-rows-with-work.md`, `docs/decisions/README.md`, DR-0029's front
matter and its scope paragraph, and this Change.
