# Proposal

## Why

Two refusal gaps were met on 2026-12-17 by the Data Department Work Guidelines repository
(`local_1fe0882b`) after a completed signature repair of its accepted history.

- `ethos lane repair-signature` on a history repair failed in
  `observe_history_repair_mapping` with `history_repair_unselected_object_changed`. The walk
  loads payloads only for the affected set and `rev-list new ^old`. A mapped replacement that
  already lies in the ancestry of `old` (for example, an earlier repaired chain that the new
  repair reuses) is in neither, so the walk refuses an object that is reachable and equal.
- `ethos lane refresh-base --strategy merge` merged the repaired candidate head into a lane
  whose history was built before the repair. The merge admitted only the merge commit itself:
  the lane head hid the superseded objects behind it. Closeout then carried the superseded
  commit (an empty-email author, `aa62305a`) into the accepted history, and GitHub refused the
  protected branch update (`GH006`, verification `no_user`).

## What Changes

- `observe_history_repair_mapping` loads the payload of a mapped object on demand when it is
  not among the affected set or `rev-list new ^old`, and keeps the same payload equality check.
- `commit_range_admission_report` refuses a proposed history that introduces an object a
  completed signature repair superseded beyond its accepted prefixes. One gap names the
  superseded commit. Refreshing such a lane onto the accepted history therefore requires a
  history rewrite (rebase), not a merge.
- Regression tests cover both; the changelog gains one line per fix under Unreleased, Fixed.

Not breaking: the refusals replace wrong acceptance and wrong refusal; the valid repair and
the rebased lane still pass.

Out of scope: automatic re-mapping of a lane onto a repaired history; the `defects/` entry for
plain in-lane merges already recorded as `plain-merge-in-a-lane-brings-commits-that-nothing-judged`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the behavior restores the existing commit-range and repair contracts, so the Change sets
`skip_specs`.

## Impact

- `src/ethos/adapters/repo/commit/history.py`, `src/ethos/adapters/repo/commit/signature.py`,
  `src/ethos/adapters/repo/commit/integration.py`, `src/ethos/contracts/codes/gaps.toml`.
- Tests in `tests/unit/adapters/repo/commit/test_history_repair_closure.py`.
- `CHANGELOG.md`.
