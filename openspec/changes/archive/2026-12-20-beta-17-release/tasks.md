# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.2.0-beta.17` and turn `[Unreleased]` into the `0.2.0-beta.17` entry,
      dated the day of the tag. Done when `VERSION` reads `0.2.0-beta.17` and
      `changelog_errors(target="0.2.0-beta.17")` returns `()`. Read at `b472aac3f`: `VERSION` is
      `0.2.0-beta.17`, the entry is dated 2026-12-19 and `changelog_errors(target="0.2.0-beta.17")`
      returned `()`.
- [x] 1.2 State every change the census found missing and answer every flagged line (census of
      2026-12-19, `build/runtime/work/beta-17/census-unreleased-20261219.md`, rows MISSING M1-M4
      and flags F1-F6). Done when each MISSING row has a line in the entry, each flag is answered
      by an edit or a stated removal, and `git diff v0.2.0-beta.16..d7eb0d7ff` shows no other
      landing that needs a line. M1-M4 each have a line; F1-F5 moved from the beta.16 section into
      the entry, F6 rewritten from its defect entry, and the two other defect lines added. After
      the merge refresh onto the landing head `0c3cd59d8` of `review-verified-defects`, the range
      is `v0.2.0-beta.16..0c3cd59d8` (222 commits, 209 non-merge, 17 archived Changes): M5
      (`positive-contract`) has a line, and the five Fixed lines that Change wrote under
      `[Unreleased]` are in the entry.
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts. Read at
      `f69e9c720`: recorded and derived are beta.16, beta.15 and beta.14 as `attested-main`, 16
      subjects, 8 unread and 0 required gaps; the record before held beta.15 and beta.14 only and
      failed as `release_upgrade_from_incomplete:0.2.0-beta.16`.
- [x] 1.4 Delete the known-defect entries whose repair ships here and name them (design decision 4).
      Done when no entry under `defects/` reads `state: "closed"`, every entry holds a non-empty
      `since`, and the entry names each deleted one with a count taken at the lane head.
      `lane-write-identity-is-caller-supplied` is deleted at `1938a9e51` and
      `lease-actor-mismatch-names-no-handoff` by the review repairs (finding 1); 104 entries
      remain, none reads `state: "closed"` and each holds a non-empty `since`.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
      Reviewed 2026-12-20 00:16 by an independent agent that had not seen the lane, read-only, over
      `d7eb0d7ff..b0928317f`: five findings, verdicts in design.md "Review findings (2026-12-20)";
      findings 1, 2, 3 and 5 are answered in the tree and finding 4 is answered in design.md.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head. Passed
      2026-12-20 09:51:23 at lane head `d464fa49b` (tree e59f3862): 0 findings, affected tests 121
      of 569 test files, 1877 passed, 1 skipped in 15m40s; host ticket
      `01797730529876832000-63447-58bb8120211f61d6` admitted 09:35:29, released 09:51:23.
- [x] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate it runs on the committed head. Passed 2026-12-20 09:54:13 at lane head `d464fa49b`:
      verdict pass, state observed, 28 gates passing, 0 failing, 6 not_run (build, javascript-tests,
      unit-architecture, local-install-smoke, generated-artifacts, release-sbom), required_gaps [];
      evidence `build/runtime/work/hardening/lane/readiness-b17-d464fa49b.json`, next step
      `ethos prove --full --execute`.
- [x] 2.4 Write the step list of the release after this one with each step this release taught.
      Done when `due/beta-18-release.md` carries the frozen beta's header (moved from
      `due/beta-17-release.md`, D-185) and the steps this release taught, and `due/beta-17-release.md`
      is the early prerelease file. The files sit in the ETHOS checkout at
      `build/runtime/work/hardening/lane/due/`, under the ignored `build/` tree, as every `due/`
      file does; they are on the host and not in a commit, and no reader can check this task from
      the repository. Written 2026-12-19 23:58-00:00: `beta-18-release.md` holds the moved frozen
      header and steps 52-55; `beta-17-release.md` is the early prerelease file with steps 40-51.
- [x] 2.5 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code. Run 2026-12-20 10:36-11:52 at lane head
      `238b661b9` on the host's 16 other governed trees, one host ticket each (README and result
      JSONs at `build/runtime/work/beta-17/copies-20261220/`). 12 pass with no gap (9 directly;
      openai-responses-proxy through the candidate's installed runtime form; rethinking-work and
      web-ingestion-benchmark on a re-run with their own CI launch environment, their controls
      identical). architecture-publisher (13 gates, 12 gaps) and filmkit (13, 5) report the same
      lists as the accepted runtimes of 0.2.0-beta.16; `ethos-film` (13, 8) reports the identical
      list under 0.2.0-beta.15. di-effect (18 gates, 10 gaps, root
      `source_generated_bytes_mismatch:.github/workflows/ci.yml`) is the one tree that reports a
      gap its accepted 0.2.0-beta.16 does not (18, 0); the owner waived it for this release alone
      (DR-0049, 2026-12-20). The entry prints each gap code count; the independent reader was
      asked 2026-12-20 11:58 and reads before the tag.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.16,v0.2.0-beta.15`,
  and the release-day job (`release-day.zsh`); if a landing follows the release head before the tag,
  the entry is read against the diff from the release head to the tag's head.
- The tag word is the owner's 2026-12-19 05:55:46 choice (D-185); the GitHub release
  protected-environment approval stays his own click (D-2).
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in `design.md` why it moved; a date is written for the day the tag is made, not the day
  the Change was prepared.
