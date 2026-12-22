# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.2.0-beta.18` and turn `[Unreleased]` into the `0.2.0-beta.18`
      entry, dated the tag's day. Done when `VERSION` reads `0.2.0-beta.18` and
      `changelog_errors(target="0.2.0-beta.18")` returns `()`. Read at `157223ce0`: `VERSION` is
      `0.2.0-beta.18`, the entry is dated 2026-12-26 and `changelog_errors(target="0.2.0-beta.18")`
      returned `()`; committed at `a8a2965ae`. The entry date moved to 2026-12-21, the tag's day,
      at `b533f183d`; read there: `VERSION` is `0.2.0-beta.18`, the entry is dated 2026-12-21 and
      `changelog_errors(target="0.2.0-beta.18")` returned `()`. The entry date moved again to
      2026-12-22, the tag's day, in the 2026-12-22 follow-up commit (design.md "Follow-up
      (2026-12-22)"); the entry is dated 2026-12-22.
- [x] 1.2 State every change the census found missing and answer every flagged line (census of
      2026-12-21, `build/runtime/work/beta-18/census-unreleased-20261221.md`, row M1 and flags
      F1-F3). Done when M1 has its lines in the entry, each flag is answered by an edit recorded in
      design.md decision 5, and `git diff v0.2.0-beta.17..<release head>` shows no other landing
      that needs a line. M1 has its `### Added` bullet and F1-F3 are rewritten as design decision
      5 asks; `git diff --stat 2dca279f2..157223ce0` is `VERSION`, `CHANGELOG.md`,
      `.ethos/release.toml` and this Change's four files only.
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts. Read at
      `1b51acfb3`: pass, 0 gaps; derived and recorded are beta.17, beta.16, beta.15 and beta.14 as
      `attested-main`; 17 subjects (1 pins beta.17, 2 beta.16, 11 beta.15, 2 beta.14, 1 beta.12
      whose record names an unsupported release), 0 unread; the run at `a8a2965ae` before the
      record failed as `release_upgrade_from_incomplete:0.2.0-beta.17`. Named at `157223ce0`.
- [x] 1.4 Delete the known-defect entries whose repair ships here and name them (design decision
      4). Done when no entry under `defects/` reads `state: "closed"`, every entry holds a
      non-empty `since`, and the entry names each deleted one with a count taken at the lane head.
      None deleted: 104 entries at `157223ce0`, none reads `state: "closed"`, each holds a
      non-empty `since`, and the entry names none.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
      Reviewed by agent `a185a218ed6737aa3`, which had not seen the lane: pass with notes, no
      must-fix, over `git diff 2dca279f2 bb0a8cf1f`; seven comments, each answered in design.md
      "Review findings (2026-12-21)" and in `d193f2d76`; the reviewer verified `d193f2d76`: pass,
      no must-fix.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head. Run at
      `dcd5e9539` (check-chain `b18-dcd5e95`): pre-check passed with 0 findings; 123 of 572 test
      files selected, 2013 passed, 1 skipped in 566.02 s; ticket
      `01797825932298149000-60550-4837574eb50837a0` admitted 12:32:09, released 12:41:56; stamp
      tree `e6b4e190…` (`precheck-status-b18-dcd5e95.json`).
- [x] 2.3 Pass readiness at the lane head. Done when `ethos prove --readiness --execute` passes
      every gate it runs on the committed head. Run at `dcd5e9539`: pass, state observed, 28
      gates, 6 not run (`build`, `javascript-tests`, `unit-architecture`, `local-install-smoke`,
      `generated-artifacts`, `release-sbom`), required gaps []; ticket
      `01797828117304218000-27401-5443fde73d783cff` queued 12:41:57, released 12:56:29
      (`readiness-b18-dcd5e95.json`).
- [x] 2.4 Write the step list of the release after this one with each step this release taught.
      Done when the next release's due file, or `due/beta-18-release.md` while no successor is
      named, holds the steps this release taught and every earlier list stays reachable from it.
      Done: `due/beta-18-release.md` (host file, not committed) holds steps 56-62 "Steps that
      0.2.0-beta.18 taught", written 2026-12-21, and links the earlier list of beta.17 (steps
      36-51 in `beta-17-release.md`/this file's inheritance) and steps 52-55 it inherits.
- [x] 2.5 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code. Rounds at the lane head, README and result
      JSONs under `build/runtime/work/beta-18/`: `copies-20261221/` (round 1, 16 trees at
      `dcd5e9539`), `copies-20261221-head/` (round 2), `copies-20261221-final/` (round 3),
      `copies-20261222-head/` (round 4, 19 trees at `e6263e7e3`, openai-responses-proxy's
      installed-runtime proof and 4 controls), `copies-20261222-blockcheck/` (4 blocking trees at
      their newest heads) and `copies-20261222-final/` (round 5, at the archive head). At
      `e6263e7e3`: 13 others pass with no gap (agent-rules, aigw-cli,
      architecture-publications, data-department-recruitment, data-department-work-guidelines,
      ddwg-film, dmgr, local-models, memory-ops, openai-responses-proxy-rust, rethinking-work,
      symphron, toolchain-management); openai-responses-proxy passes from the candidate's
      installed runtime form (its control under 0.2.0-beta.15 also passes); 4 block on gates of
      their own: architecture-publisher (13 gates, 12 gaps), di-effect (18, 10, root
      `source_generated_bytes_mismatch:.github/workflows/ci.yml`, waived by DR-0051),
      `ethos-film` (13, 8) and filmkit (13, 5), each reporting the identical list under the
      runtime it accepts except di-effect, whose accepted 0.2.0-beta.16 passes (18, 0).
      web-ingestion-benchmark blocked at its dev `3185015` with 8 gaps, led by a required
      `controlled-web-ingestion-ci-projection` gate whose output read generated projection
      drift on `.github/workflows/verify.yml`; its repair landed on its dev `058913fe4` and
      the copies run reads it there passing (16, 0). The entry prints each gap code count; the
      independent reader (session `local_1a975ba8`, ETHOS 仓库纳管) reads the copies run before
      the tag.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.17,v0.2.0-beta.16`,
  and the release-day job; if a landing follows the release head before the tag, the entry is read
  against the diff from the release head to the tag's head.
- The tag day is 2026-12-22, the day the acceptance chain completes (owner words 2026-12-21
  10:10:43 「为什么保持原日期？越快越好啊」, which moved DR-0048's 12-26 day for this release; the
  owner's 2026-12-22 11:07:49 words 「采取完整彻底的方案，需要哪些步骤」 kept the chain open until
  web-ingestion-benchmark's repair landed; D-190 and D-192); the GitHub release
  protected-environment approval stays the owner's own click (D-2).
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in `design.md` why it moved; a date is written for the day the tag is made, not the day
  the Change was prepared.
