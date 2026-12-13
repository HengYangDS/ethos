---
title: "A lane write admits any caller that copies the Lease holder's ref"
state: "open"
since: "v0.2.0-beta.14"
workaround: >-
  Read the lease's holder_ref before writing and compare it with your own session id; never pass
  another session's ref. Work as the holder only inside your own session.
---

A Work Lane admits a write when the caller-supplied actor string equals the Lease's `holder_ref`
(`work_lane_transition_gaps` and the lease operations compare `ETHOS_ACTOR` text). Knowing another
session's ref therefore grants that session's write authority: on 2026-12-11 between 20:55 and 21:08
one session passed another session's ref into the other's lane and committed its uncommitted Change
there (met under 0.2.0-beta.14). The comparison proves a string was copied, not that the writer is
the holding process; the repair is tracked in the Change `lane-write-lease-holder`.
