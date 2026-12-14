---
title: "The root form of `lane retire landed` answers a pass that the branch form refuses"
state: "open"
since: "v0.2.0-beta.14"
workaround: >-
  Run `ethos lane retire landed --branch <lane> --expect-head <lane head>` from any root.
---

`ethos lane retire landed`, run without `--branch`, answers a pass and a continuation that applies
without `--branch`. The admission itself refuses that apply with `retire_branch_required`, so the
root form's next action is refused in turn. In the code, `landed_gaps()` folds a lane's gaps only
`if branch and lanes`, so the root form never reads the lane's own blockers, and
`retirement_target()` takes `lanes[0]` as the authority, which may be another lane than the one the
root holds.

Measured on one lane: the root form passed and its apply answered `retire branch required`; the
branch form listed 45 unreviewed items in the same lane, and after they were deleted the branch
form's apply retired the lane. Reported 2026-12-14 at 20:43 local by one governed repository's
session under 0.2.0-beta.14, and read in this product's code at the accepted head `6903eb095` the
same evening.

Repaired in the Change `refusal-repairs`, not yet released: the root form resolves the lane linked
at that root — by its path, else by the branch the root has checked out — folds exactly that lane's
gaps, and its continuation carries `--branch`. `retire_branch_required` remains for an apply whose
root names no lane, which is the accepted root. The regressions are
`tests/unit/lanes/retirement/test_linked_public_boundaries.py::test_landed_root_form_projects_the_lane_linked_at_that_root`
and its neighbour for a root without a lane.
