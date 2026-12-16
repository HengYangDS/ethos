# Proposal

## Why

The model review of `test-budget-step-130`, read over `d4adff34a..bb8624e18`, found the record
behind the step partly inaccurate and its removal evidence out of date. The record said that the
lane `release-age-readers` comes after `lane-write-lease-holder` with tests not measured yet, but
that lane landed on 2026-12-14 (`727845e74`) and its tests are already inside the 121,710 reading
at `dev`. It said the lane's Changes are archived while naming an open Change on the same lane,
and did not say where the 125,477 reading sits relative to `repeated-test-helper-repair`. DR-0045
reused DR-0043's reading of the lane's tests at `2721e65c2`, when they added 1,547 line-equivalents,
and the lane's head `bb8909077` adds 3,767. No changelog line has recorded the ceiling since
0.2.0-beta.14, which last states 120,000.

## What Changes

- DR-0045 and the archived `test-budget-step-130` Change's proposal, design and tasks state the
  facts as measured: `release-age-readers` has landed; which Changes of `lane-write-lease-holder`
  are archived at `bb8909077` and that `repeated-test-helper-repair` is open at that head with its
  commit in the measured tree; and which head each figure is read at.
- DR-0045 records a fresh read-only reading of the tests `lane-write-lease-holder` adds at
  `bb8909077` and the removal figure that follows from it.
- `CHANGELOG.md` adds one `Changed` line under `[Unreleased]` for the ceiling from 120,000 to
  130,000, noting that a governed repository observes neither number.
- The decision, the ceiling and its policy file do not change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`docs/decisions/dr-0045-test-budget-step-130.md`,
`openspec/changes/archive/2026-12-16-test-budget-step-130/proposal.md`,
`openspec/changes/archive/2026-12-16-test-budget-step-130/design.md`,
`openspec/changes/archive/2026-12-16-test-budget-step-130/tasks.md`, `CHANGELOG.md`, and this
Change. No product, tool or test code changes.
