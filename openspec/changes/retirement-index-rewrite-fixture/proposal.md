# Proposal

## Why

The full proof of ETHOS head `090047474` (queued 2026-12-12 22:25:38Z, released 23:03:12Z) failed
at `unit-architecture` on one test and nothing else, 1 failed of 7932:
`tests/unit/lanes/retirement/test_content_index.py::test_a_refreshed_stat_cache_does_not_void_the_reviewed_receipt`,
with `AssertionError: the fixture did not rewrite the index` (the same inode before and after
`git status --porcelain`). The host's 1-minute load was near 20. The test passed alone three of
three, about 4 s each.

The test assumes that `git status` rewrites the index. Git rewrites it only when the refresh
changed an entry or an entry is racily clean, that is, when its recorded modification time is not
older than the index file's. The fixture commits and then derives a receipt; on a quiet host both
fall within one second and the entries are racy, while on a loaded host the index is written in a
later second and Git leaves the file alone. The last test of the same file,
`test_a_receipt_written_before_staged_binding_binds_the_index_file_exactly`, makes the same
assumption: it expects `git status` to change the index file's identity, so the same condition
would end it with `DID NOT RAISE`.

## What Changes

- One helper in the test file makes Git's rewrite certain: it sets the index file's modification
  time to that of a tracked file, which makes that entry racily clean, runs
  `git status --porcelain`, and asserts that the index file's inode changed, so Git, not the
  helper, replaced the file. Both tests call it in place of their bare `git status`.
- Nothing in the product changes; the receipt's binding and its refusals are the same.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change touches one test file only; it declares `skip_specs`.

## Impact

- Tests: `tests/unit/lanes/retirement/test_content_index.py`.
- Defect record: `defects/retirement-index-rewrite-test-timing.md`, which the beta.15 release adds;
  this Change closes it once the lane holds it.
- Every lane's full proof on a loaded host, which either test can end at `unit-architecture`.
