# Tasks

## 1. Release entry

- [ ] 1.1 Move the product version to 0.2.0-beta.13. Done when the lane's `ethos --version` reports
      0.2.0-beta.13 and the tests that read the version or the changelog pass.
- [ ] 1.2 Turn `[Unreleased]` into the `0.2.0-beta.13` entry, completed from the census of
      2026-12-03 (design decision 2). Done when `changelog_errors` reports nothing with
      0.2.0-beta.13 as its release target; the entry states each of the census's six missing or
      misplaced changes; each of its five uncertain findings is stated or left out with its reason
      recorded here; the line of the previous entry for a change made after its tag stands in this
      entry; and the entry states the law by state, the result of the copies run and where the known
      open defects are kept with their count at the lane head.
- [ ] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head against the committed `[release.upgrade_from]`, and the entry names the
      release with that command's counts of subjects and of unread records.
- [ ] 1.4 Fill the release's fields in the closed known-defect entries. Done when every entry whose
      state is `closed` holds a `fixed_in`, the four closed since the previous tag hold
      `fixed_in = "v0.2.0-beta.13"`, no entry holds an empty `since`, and a reading of every entry
      by the reading rules of the `known-defect-entries` design names none as malformed.
- [ ] 1.5 Read the second reader's nine findings against `dev` and the existing entries (design
      decision 3). Done when each that still stands is an entry under `defects/` with its `since`,
      each that does not is struck with the reading that showed it, and the repair of the gate
      scratch makers that landed in `ec3456aad` is stated in the entry.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when the review covers
      every changed path of the lane and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a path the lane changes. Done when none reports a finding on the committed head.
- [ ] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate that it runs on the committed head.

## Workflow follow-up

- The reader's pass is repeated on the release head. Each readable tree has a preview equal to its
  reading on the candidate, or a passed full proof, or is named with its reason, by the reader's
  record. No tag is created while a copy shows a new required gap or a new refusal, and the weekly
  page of the tag day states the result.
- The release head is qualified on both Forges before the signed tag. The build, the publication
  and the journey follow by the release guide.
- The release audit is read again before the tag; the tag step compares its unfixed findings with
  the release's recorded list.
