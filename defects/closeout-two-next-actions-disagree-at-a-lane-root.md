---
title: "A closeout run from a lane root answers two next actions that disagree"
state: "open"
since: "v0.2.0-beta.14"
workaround: >-
  Run the closeout at the accepted root, with that root's own accepted and candidate heads.
---

`ethos land --closeout`, run from a Work Lane root, refuses `accepted_root_required` and computes
its next action from the root it ran in: `closeout_resolution` falls through to
`closeout_apply_command(repo, …)` with the lane's head as `--expect-head`, and that preview is
refused in turn, while the same result's `closeout_bootstrap.command` names the accepted root and
does run. The two entries of one result disagree, so a reader who follows the first is sent in a
circle.

Measured 2026-12-14 at 20:53 local by one governed repository's session under 0.2.0-beta.14, and
read in this product's code at the accepted head `6903eb095` the same evening.

Repaired in the Change `refusal-repairs`, not yet released: when `accepted_root_required` is
present, the continuation is computed once from the accepted root the gap names, reading that
root's own `integration_coordinates`, with `ethos status --root <accepted root> --json` as the
fallback. A continuation never carries the lane's head as `--expect-head`. The regression is
`tests/unit/cli/test_contracts_closeout.py::test_closeout_from_a_lane_root_names_the_accepted_roots_own_coordinates`.
