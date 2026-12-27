# Tasks

## 1. Remove the tag parameter

- [ ] 1.1 Remove `tag` from `promote_release` and from `_selection_tag` in
      `src/ethos/adapters/mutation/accepted/release.py`; update the comments that speak of a
      supplied tag. Done when `promote_release` has no `tag` parameter and the module's tests
      pass.
- [ ] 1.2 Update the two test call sites in `tests/unit/cli/land/test_release.py` that pass
      `tag=`; the derived `v1.2.3` is what they assert. Done when
      `tests/unit/cli/land/test_release.py` passes unchanged in its assertions.
- [ ] 1.3 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
