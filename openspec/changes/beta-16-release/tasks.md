# Tasks

## 1. Release entry

- [ ] 1.1 Move `VERSION` to `0.2.0-beta.16` and turn `[Unreleased]` into the `0.2.0-beta.16` entry,
      dated the day of the tag. Done when `VERSION` reads `0.2.0-beta.16` and
      `changelog_errors(target="0.2.0-beta.16")` returns `()`.
- [ ] 1.2 State every change the census found missing and answer every flagged line (census of
      2026-12-16, `build/runtime/work/beta-16/census-unreleased-20261216.md`, rows MISSING and
      flags). Done when each MISSING row has a line in the entry, each flag is answered by an edit
      or a stated removal, and `git diff 9eab17bf2..d4adff34a` shows no other landing that needs a
      line.
- [ ] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts.
- [ ] 1.4 Delete the known-defect entries whose repair ships here and name them (design decision 4).
      Done when no entry under `defects/` reads `state: "closed"`, every entry holds a non-empty
      `since`, and the entry names each deleted one with a count taken at the lane head.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.
- [ ] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate it runs on the committed head.
- [ ] 2.4 Write the step list of the release after this one with each step this release taught.
      Done when `due/beta-17-release.md` carries them, dated the day this Change was prepared.
- [ ] 2.5 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.15`, and the
  release-day job; if a landing follows the release head before the tag, the entry is read against
  the diff from the release head to the tag's head.
- The tag needs the owner's own word (D-2); the 14:27:34 choice named the release, not the tag.
