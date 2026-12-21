# Tasks

## 1. Release entry

- [ ] 1.1 Move `VERSION` to `0.2.0-beta.18` and turn `[Unreleased]` into the `0.2.0-beta.18`
      entry, dated 2026-12-26. Done when `VERSION` reads `0.2.0-beta.18` and
      `changelog_errors(target="0.2.0-beta.18")` returns `()`.
- [ ] 1.2 State every change the census found missing and answer every flagged line (census of
      2026-12-21, `build/runtime/work/beta-18/census-unreleased-20261221.md`, row M1 and flags
      F1-F3). Done when M1 has its lines in the entry, each flag is answered by an edit recorded in
      design.md decision 5, and `git diff v0.2.0-beta.17..<release head>` shows no other landing
      that needs a line.
- [ ] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts.
- [ ] 1.4 Delete the known-defect entries whose repair ships here and name them (design decision
      4). Done when no entry under `defects/` reads `state: "closed"`, every entry holds a
      non-empty `since`, and the entry names each deleted one with a count taken at the lane head.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.
- [ ] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate it runs on the committed head.
- [ ] 2.4 Write the step list of the release after this one with each step this release taught.
      Done when the next release's due file, or `due/beta-18-release.md` while no successor is
      named, holds the steps this release taught and every earlier list stays reachable from it.
- [ ] 2.5 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.17,v0.2.0-beta.16`,
  and the release-day job; if a landing follows the release head before the tag, the entry is read
  against the diff from the release head to the tag's head.
- The tag day is 2026-12-26 (DR-0048; D-190 and D-192); the GitHub release protected-environment
  approval stays the owner's own click (D-2).
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in `design.md` why it moved; a date is written for the day the tag is made, not the day
  the Change was prepared.
