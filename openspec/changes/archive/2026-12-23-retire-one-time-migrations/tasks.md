# Tasks

## 1. Remove the migrations

- [x] 1.1 Remove the old runtime locator from activation, the install result and its test. Verify
      that the activation tests pass and that nothing under `src` names it.
- [x] 1.2 Remove the migration of the first Lease table with its gap code. Verify that such a table
      reads as incompatible, that an install refuses it with the reset as its next action, and that
      the authorized reset replaces it.
- [x] 1.3 Remove the version 2 manifest reader. Verify that such a manifest is reported as before,
      without a source.
- [x] 1.4 Remove the supply mode for unrecorded installations and both switches. Verify that the
      command plans and releases absent consumers as `--release-absent` did.

## 2. Close

- [x] 2.1 Regenerate the command reference, and update the two pages and `CHANGELOG.md`. Verify that
      the projection check and the prose checks pass.
- [x] 2.2 Measure the source budget before and after. Verify that both totals fall.
- [x] 2.3 Run the architecture tests and the full precheck on the lane. Verify that both pass.
