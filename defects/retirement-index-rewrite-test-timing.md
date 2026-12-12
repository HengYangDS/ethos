---
title: >-
  A retirement test assumes that `git status` always rewrites the index, and fails on a loaded proof
  host when it does not
state: "open"
since: "v0.2.0-beta.15"
workaround: >-
  Run the full proof again; the test passed when run alone.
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
`893c3489f` and `841a90ae2` (2026-12-12), first released here. The repair makes the fixture create
the condition the assertion needs instead of assuming it.
