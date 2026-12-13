---
title: >-
  Two retirement tests assume that `git status` always rewrites the index, and can fail when it does
  not
state: "closed"
since: "v0.2.0-beta.15"
workaround: >-
  Run the full proof again, without `GIT_OPTIONAL_LOCKS=0` in its environment; the first test passed
  when run alone.
---

Read on 2026-12-13 from a full proof of ETHOS head `090047474` (lane
`work/20261212-proof-readiness`), queued 22:25:38Z and released 23:03:12Z: 7,930 tests passed, 1
skipped and 1 failed, under a 1-minute host load near 20. The failure is the test
`test_a_refreshed_stat_cache_does_not_void_the_reviewed_receipt` in
`tests/unit/lanes/retirement/test_content_index.py`, at its assertion "the fixture did not rewrite
the index": the lane's index file kept its inode across `git status --porcelain`. The same test
passed alone three times at 23:04Z.

The test's premise is that Git rewrites the index whenever it refreshes its stat cache. The
session that ran the proof read that Git rewrites it only when the refresh changes an entry, which
depends on whether an entry is racily clean, so the outcome depends on timing. The test came in
`893c3489f` and `841a90ae2` (2026-12-12), first released here.

A second test in the same file,
`test_a_receipt_written_before_staged_binding_binds_the_index_file_exactly`, rests on the same
premise: it runs `git status --porcelain` and expects the stored receipt to be refused with
`retirement_content_drift`, which fails with "DID NOT RAISE" when Git leaves the index alone. It
came in `893c3489f` and is first released here too.

A second condition stops the rewrite whatever the timing. With `GIT_OPTIONAL_LOCKS=0` in the
environment, `git status` takes no optional lock and does not write the index: in a scratch
repository under Git 2.56.1 on 2026-12-13, after a file's stat changed, `git status --porcelain`
kept the index's inode with that setting and replaced it without. The session repairing the tests
reported the same day that an ambient `GIT_OPTIONAL_LOCKS=0` failed both of them. The repair makes
each fixture create the condition its assertion needs instead of assuming it.

Closed on 2026-12-13 by Change `retirement-index-rewrite-fixture`: both tests call one helper that
sets the index file's modification time to a tracked file's, which makes an entry racily clean
whatever the host's load, runs `git status --porcelain` with `GIT_OPTIONAL_LOCKS=1` and requires a
new inode. The file passes with and without an ambient `GIT_OPTIONAL_LOCKS=0`, serially and with two
workers.
