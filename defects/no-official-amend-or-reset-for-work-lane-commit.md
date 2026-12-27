---
title: "A committed work-lane change has no official amend or reset path"
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  Commit a revert and redo the archive-change, which adds two commits per correction; or move the
  ref with the product's own lane operations.
---

After committing in a work lane, `git reset --hard <commit>` to correct a message is refused by
the lane hook with `work_lane_ref_transition_stale` or `lease_holder_mismatch`, and ETHOS offers
no official amend or reset path. Correcting one text in a record therefore adds a revert commit
and a second archive-change (about two extra commits per correction; four in one repository's
DR-0085 and DR-0086). Whether the refusal was only the session's holder ref not matching the
lease holder is not settled here.

Reported by di-effect on 2026-12-27 (evidence
`build/evidence/retrospective/2026-12-27-deep-retrospective.md` Part 1 and Part 2).
