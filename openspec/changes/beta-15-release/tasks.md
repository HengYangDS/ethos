# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.2.0-beta.15` and turn `[Unreleased]` into the `0.2.0-beta.15` entry,
      dated the day of the tag. Done when `VERSION` reads `0.2.0-beta.15` and
      `changelog_errors(target="0.2.0-beta.15")` returns `()`. Read at `423c2ec10`.
- [x] 1.2 State the ten changes the census found missing and correct the nine flagged lines (census
      of 2026-12-13, rows MISSING and flags F1-F9). Done when each MISSING row has a line in the
      entry, each flag is answered by an edit, and `git diff 95e88ea5a..<lane base>` shows no other
      landing that needs a line. Done at `423c2ec10`; `git diff 95e88ea5a..8d84dd54d` holds only
      the repair `starter-formation-interpreter`, whose repaired code (`1e8e63cb8`) is in no tag and
      is stated by the formed-starter line.
- [x] 1.3 Move the peer-history line from `[0.2.0-beta.13]` to the entry (design decision 1). Done
      when the line stands under Added in `0.2.0-beta.15` and no longer under `0.2.0-beta.13`.
      Done at `423c2ec10`; neither tag's `CHANGELOG.md` held the line
      (`git show v0.2.0-beta.13:CHANGELOG.md` and `v0.2.0-beta.14`, 0 matches each).
- [x] 1.4 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed `[release.upgrade_from]`,
      and the entry names the release with its counts. Passed at `c4aa3edaf`:
      the derived releases are 0.2.0-beta.14 and 0.2.0-beta.12, 15 subjects (14 pin 0.2.0-beta.14,
      1 pins 0.2.0-beta.12), 6 records unread.
- [x] 1.5 Delete the closed known-defect entries and name them (design decision 4). Done when no
      entry under `defects/` reads `state: "closed"`, every entry holds a non-empty `since`, the
      entry names each deleted one, the figures in the defects line match a count at the lane head,
      and each candidate in `due/known-defect-candidates.md` recorded since 2026-12-07 is an entry
      or struck with its reading. Done at `423c2ec10`:
      99 entries, none closed, none with an empty `since`. The candidates file no longer exists: the
      candidates that still held became the fifteen entries of `defect-candidates-1209` on
      2026-12-09, among the 25 entries added since the previous tag.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.
- [ ] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate it runs on the committed head.
- [ ] 2.4 Write the step list of the release after this one with each step this release taught.
      Done when `due/beta-16-release.md` carries them, dated the day this Change was prepared.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.14`, and the
  release-day job; if a landing follows the release head before the tag, the entry is read against
  the diff from the release head to the tag's head.
- The owner is told that the tag moved from 2026-12-12 to the day it is made, and why.
