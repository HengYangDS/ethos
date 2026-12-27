# Tasks

## 1. Remove the tag parameter

- [x] 1.1 Remove `tag` from `promote_release` and from `_selection_tag` in
      `src/ethos/adapters/mutation/accepted/release.py`; update the comments that speak of a
      supplied tag. Done when `promote_release` has no `tag` parameter and the module's tests
      pass. Evidence: committed at `73aacfda2` (rebased to `f72167dac`); `promote_release` and
      `_selection_tag` take no tag; the 30 cases of `tests/unit/cli/land/test_release.py` passed
      in the lane's worktree.
- [x] 1.2 Update the two test call sites in `tests/unit/cli/land/test_release.py` that pass
      `tag=`; the derived `v1.2.3` is what they assert. Done when
      `tests/unit/cli/land/test_release.py` passes unchanged in its assertions. Evidence: both
      call sites stop passing `tag=`; the module's 30 cases passed at the lane head (30 passed,
      in chunks of at most two minutes each), and the model review
      `0f95d0d2c..73aacfda2` reports 0 comments.
- [x] 1.3 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding. Evidence: `rtp-pc1` passed at `73aacfda2` (tree `bf4d03e87`; 51 of 582 test
      files, 609 passed, 1 skipped, 0 findings, 17:27:04); the lane was then rebased onto
      candidate/dev `cc8432d10` (docs-only) and the incremental precheck `rtp-pc2` passed at
      `f72167dac` (tree `05550d04f`).

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
