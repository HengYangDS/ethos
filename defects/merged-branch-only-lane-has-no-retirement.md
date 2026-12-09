---
title: "A merged lane that keeps only its branch and an expired lease has no retirement route"
state: "open"
since: "v0.2.0-alpha.5"
workaround: >-
  None known; whether the expired lease can be released first, so that `ethos lane retire
  absorbed-ref` applies, was not checked.
---

A lane whose worktree is gone, whose lease has expired and whose branch is merged into the accepted
branch cannot be retired. `ethos lane retire landed` takes its lanes from the worktree list only and
refuses `retire_branch_not_found` although the branch exists
(`src/ethos/adapters/mutation/lane_retirement/linked_admission.py:31-41,156`). `ethos lane retire
abandon` refuses a merged head and an expired lease unless `--review-content` is given, and with
that option it refuses `retirement_reviewed_worktree_required` (`abandonment.py:57-59,127-135`).
`ethos lane retire absorbed-ref` takes such a ref only when no lease record remains, and refuses
`absorbed_ref_lease_<state>` otherwise (`absorbed.py:98`). Met on 2026-12-08 when a session retired
this repository's merged lanes; read at dev `1b38ef741` on 2026-12-09, not run; `since` holds the
refusal codes of `landed` and `abandon`, whose logic there was not read.
