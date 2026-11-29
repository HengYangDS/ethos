# Proposal

## Why

`openspec-2-2-move` moved the embedded OpenSpec to 2.2.0 and updated the archive-readiness case for
a MODIFIED requirement that grows past 500 characters. One test of the public archive kept the
outcome of 2.0.0 for the same input: it expects the archive to run, the merged spec to fail and the
archive effect to be compensated. Under 2.2.0 the Change's own strict validation refuses that input
first, so the archive never starts. The test fails at the lane's head, and the pre-check of
2026-11-29 reported it (1 failed of 2,384).

## What Changes

- `test_public_archive_rejects_modified_canonical_warnings_before_git_cas` becomes
  `test_public_archive_refuses_an_over_long_modified_requirement_before_any_effect`. It states the
  outcome under 2.2.0: the archive blocks with `openspec_validation_failed:change:<change>` and no
  effect, the Change stays active, its repair gate passes and shows OpenSpec's one issue for the
  requirement and its length, and the same Change archives once the requirement is cut to the
  limit.
- The outcome that the old test also held, a merged canonical spec that fails strict validation
  and a compensated archive effect, stays with
  `test_public_archive_requires_authored_purpose_before_new_capability_cas` in the same module.

Not breaking: one test only.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `skip_specs: true` applies.

## Impact

`tests/unit/cli/test_openspec_archive_transition.py`.
