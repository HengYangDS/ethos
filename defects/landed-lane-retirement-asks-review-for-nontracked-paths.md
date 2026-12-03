+++
title = "A landed lane that holds a nontracked path is retired only by a reviewed abandonment"
state = "open"
since = "v0.2.0-alpha.5"
fixed_in = ""
workaround = "Run the reviewed abandonment that the refusal names; a person authorizes its content review."
+++

`ethos lane retire landed --branch <lane>` on a landed lane whose worktree holds any path that Git
does not track, an ignored one included, such as a proof's `build/` output, refuses with
`retirement_content_review_required` and asks for a user decision. Its next action is
`ethos lane retire abandon` with the lane's branch, `--review-content`, the reason code
`content-review` and a reason: the abandonment of a lane that has landed, with a content review
that a person authorizes. No command derives that review from what a proof is known to leave.

The check came with the retirement's content review on 2026-09-23, first in v0.2.0-alpha.5. It was
met again on 2026-12-03, when a landed lane of this repository was retired. The held row
`residue-class`, which would let the retirement derive the review, left 0.2.0 under DR-0035 that
day.
