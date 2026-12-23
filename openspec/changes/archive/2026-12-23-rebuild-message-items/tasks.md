# Tasks

## 1. Remove an item with its space

- [x] 1.1 Drop, in `scanned_lines`, each declared item with its line break and the blank lines that
      design D1 names. Verify with one test case for each place of D1, for an item of each kind and
      for both together, the first failing before the change.

## 2. Accept a declared item's marker

- [x] 2.1 Report `rebuild_original_marker` only for a marker that no declared span, host or path
      entry keys. Verify that a declared marker binds without a gap, and that an undeclared one
      beside it still refuses.

## 3. Close

- [x] 3.1 Record the Change under `Unreleased` in `CHANGELOG.md`. Verify that the changelog check
      passes.
- [x] 3.2 Read DDWG's `dev` history with this source, read-only and without its key. Verify that
      every message that loses an item ends with a kept line and one line break and keeps all its
      other lines, that every other message is unchanged, and that no marker in it refuses.
- [x] 3.3 Run the architecture tests and the full precheck on the lane. Verify that both pass.
