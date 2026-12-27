# Tasks

## 1. Fix the publication policy for re-created tags

- [ ] 1.1 Mark a re-created tag in `accepted_release_source`
      (`src/ethos/adapters/repo/release.py`) and skip `release_tag_policy` for it in
      `publication_source_baseline` (`src/ethos/adapters/repo/release_publication.py`). Done when
      the regression test fails before and passes after, and a new tag still runs today's policy.
- [ ] 1.2 Add the regression test in `tests/unit/cli/land/publication/test_rebuilt.py`: a rebuilt
      tag publishes while today's CHANGELOG grammar rejects the tag commit's CHANGELOG. Done when
      it fails with `release_changelog_heading_invalid:Unreleased:<peer>:refs/tags/v1.2.3` before
      the fix and passes after, with the peer receiving the rebuilt tag.
- [ ] 1.3 Record the defect in `defects/rebuild-tag-judged-under-todays-changelog-grammar.md`.
      Done when the entry names the gap, the cause, the workaround and the released fix.
- [ ] 1.4 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it. It is no task box: a box that only the proof can tick would keep the Change from
  its archive.
