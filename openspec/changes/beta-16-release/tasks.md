# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.2.0-beta.16` and turn `[Unreleased]` into the `0.2.0-beta.16` entry,
      dated the day of the tag. Done when `VERSION` reads `0.2.0-beta.16` and
      `changelog_errors(target="0.2.0-beta.16")` returns `()`.
- [x] 1.2 State every change the census found missing and answer every flagged line (census of
      2026-12-16, `build/runtime/work/beta-16/census-unreleased-20261216.md`, rows MISSING and
      flags). Done when each MISSING row has a line in the entry, each flag is answered by an edit
      or a stated removal, and `git diff 9eab17bf2..d4adff34a` shows no other landing that needs a
      line.
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts. The run at the
      head after the `VERSION` commit read `recorded` and `derived` as the pair
      `["0.2.0-beta.15", "0.2.0-beta.14"]`, `named` as beta.16, beta.15 and beta.14, 15 subjects,
      6 unread and 0 required gaps; the pair the block replaced, beta.14 with beta.12, failed as
      `release_upgrade_from_incomplete:0.2.0-beta.15`.
- [x] 1.4 Delete the known-defect entries whose repair ships here and name them (design decision 4).
      Done when no entry under `defects/` reads `state: "closed"`, every entry holds a non-empty
      `since`, and the entry names each deleted one with a count taken at the lane head. The sixth
      entry still read `state: "closed"` when this task was first ticked at `fae025e08`; the commit
      that deleted it is `057f6a827`, and the count it leaves is 102 entries, all `open`.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
      Done 2026-12-16 on `d4adff34a..d33d0e31a`: 13 of 13 paths read, no code path, 11 comments,
      each with a verdict in
      `build/runtime/work/hardening/lane/proof/review-d4adff34a-d33d0e31a.triage.md`. A second
      reader re-read the repair `cbb7985dd` and its 4 findings were answered in `899b4369d`.
      Later commits change `CHANGELOG.md`, `docs/decisions/` and this Change's own files.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head. Passed at
      `899b4369d` on 2026-12-16 in one host ticket: static checks 0 findings, then 120 of 552
      test files, 1852 passed and 1 skipped in 505.92 s, exit 0 at 21:13:36
      (`build/runtime/work/hardening/lane/proof/static-eb3c9c7593704fcd1ee918e0fdce993ee675cef9.json`
      and `precheck-eb3c9c7593704fcd1ee918e0fdce993ee675cef9.json`).
- [x] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate it runs on the committed head. Passed at `899b4369d` on 2026-12-16 at nice 10, the tier
      measured light under host rule 3: 28 gates ran, none failed, 6 left to the full proof,
      required gaps [] (`build/runtime/work/hardening/lane/readiness-b16-rd4.json`).
- [x] 2.4 Write the step list of the release after this one with each step this release taught.
      Done when `due/beta-17-release.md` carries them, dated the day this Change was prepared. The
      file sits in the ETHOS checkout at `build/runtime/work/hardening/lane/due/beta-17-release.md`,
      under the ignored `build/` tree, as every `due/` file does; it is on the host and not in a
      commit, and no reader can check this task from the repository.
- [x] 2.5 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code. Done on 2026-12-16, from `cbb7985dd` to
      `899b4369d` (the two heads differ only in `CHANGELOG.md` and `design.md`): the host
      reads 14 governed trees, ETHOS itself and 13 others, and the 13 others were proved; 10 pass,
      architecture-publisher (12 gaps) and filmkit (5) block with the same lists under their own
      runtimes, and dmgr's 12 gaps (one source gap, `source_format_drift`) are the one new
      required gap, waived for this release by DR-0045; 29 gaps by code, printed in the entry
      (`build/runtime/work/beta-16/copies-20261216/README.md`).

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.15`, and the
  release-day job; if a landing follows the release head before the tag, the entry is read against
  the diff from the release head to the tag's head.
- The tag needs the owner's own word (D-2); the 14:27:34 choice named the release, not the tag.
- If the tag does not fall on 2026-12-16, move the entry's date to the tag's day and say in
  `design.md` why it moved; a date is written for the day the tag is made, not the day the Change
  was prepared.
