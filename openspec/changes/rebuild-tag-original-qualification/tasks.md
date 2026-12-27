# Tasks

## 1. Fix the publication policy for re-created tags

- [x] 1.1 Mark a re-created tag in `accepted_release_source`
      (`src/ethos/adapters/repo/release.py`) and skip `release_tag_policy` for it in
      `publication_source_baseline` (`src/ethos/adapters/repo/release_publication.py`). Done when
      the regression test fails before and passes after, and a new tag still runs today's policy.
      Evidence: committed at `32f08cb01`; `accepted_release_source` returns
      `"recreated_tag": mapped is not None` and `publication_source_baseline` calls
      `release_tag_policy` only when `_needs_release_tag_policy` is true; the pinned functions'
      decision-density scores are unchanged (test_decision_density passes).
- [x] 1.2 Add the regression test in `tests/unit/cli/land/publication/test_rebuilt.py`: a rebuilt
      tag publishes while today's CHANGELOG grammar rejects the tag commit's CHANGELOG. Done when
      it fails with `release_changelog_heading_invalid:Unreleased:<peer>:refs/tags/v1.2.3` before
      the fix and passes after, with the peer receiving the rebuilt tag. Evidence: before the fix
      it failed with `release_changelog_heading_invalid:Unreleased:gitlab:refs/tags/v1.2.3` and
      `...:github:...`; after it passes at `32f08cb01`; `test_rebuilt.py` (9 cases) and
      `test_mapped_retag.py::test_a_recreated_tag_publishes_on_its_original_qualification` pass;
      model review `3a2c04a2f..32f08cb01` reports 1 medium comment, kept in the triage and the
      design (`40a972c6b`).
- [x] 1.3 Record the defect in `defects/rebuild-tag-judged-under-todays-changelog-grammar.md`.
      Done when the entry names the gap, the cause, the workaround and the fix commit. Evidence:
      committed at `3a2c04a2f`; the entry names the gap codes, the cause at
      `release_publication.py:84` and `release_tag_policy`, the workaround and the measured DDWG
      case; the fix commit is `32f08cb01`.
- [x] 1.4 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding. Evidence: `rtb-pc1` passed at `40a972c6b` (tree `9baeeba86`; 89 of 582 test files,
      1222 passed, 1 skipped, 768.15 s, 0 findings, 21:32:23).

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
