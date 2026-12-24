# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.3.0-beta.1` and turn `[Unreleased]` into the `0.3.0-beta.1` entry,
      dated 2026-12-24, the tag's day. Done when `VERSION` reads `0.3.0-beta.1` and
      `changelog_errors(target="0.3.0-beta.1")` returns `()`. Done at `ce3dc6af2`: `VERSION` is
      `0.3.0-beta.1`, the entry is dated 2026-12-24, `changelog_errors(target="0.3.0-beta.1")`
      returned `()`, and an empty `## [Unreleased]` heading stands above the entry.
- [x] 1.2 State every change the census found, name each incompatibility and its migration, and
      name the not-qualified journeys. Done when the entry names every observable change of the
      nine Changes archived since `v0.2.0` and the journeys the target does not qualify. Done at
      the review: the nine archived Changes of `v0.2.0..1a72e6303` are accounted for; both
      incompatible entries name their migration; the `format-gates-cost` report difference, the
      format-root fix and the repaired defect are named; the not-qualified journeys are named.
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed `[release.upgrade_from]`,
      and the entry names the derived releases with their counts. Read at `f4cc46851`: pass, 0
      gaps; derived 0.2.0 as `attested-main`; 16 subjects pin 0.2.0, 0 unread, 0 unrecorded; the
      entry names the count.
- [x] 1.4 Check `defects/`: delete every entry whose repair ships in this release and name it in
      the entry. Done: `retire-supply-release-absent-ignores-grace-days`, whose options
      `retire-one-time-migrations` removes, is deleted and named in the entry; 103 entries remain.
      The one closed entry, `accepted-ref-no-recovery-to-attested-head`, was repaired in 0.2.0
      and is left unchanged and named in the design.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
      Done at `12c1b7ea0`: a fresh general-purpose agent reviewed `1a72e6303..12c1b7ea0`; five
      findings (two missing CHANGELOG lines, the repaired defect, two nits) were answered in
      `12c1b7ea0` and confirmed resolved; no code path changed; record at
      `hardening/lane/proof/review-release-0-3-0-beta-1.md`.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head. Pre-check
      b1pc1 at `12c1b7ea0`: passed, 0 findings; static checks passed; impacted tests 121 of 571
      test files, 1,920 passed, 1 skipped in 674.47 s (`hardening/lane/precheck-b1pc1.launch.out`,
      ended 10:53:23).

## Workflow follow-up

- Archive with `archive-all.zsh`, the full proof at the archive head, land, closeout and bootstrap
  the accepted root.
- Before the landing, rehearse the release build on GitHub: publish the lane's proposal ref and
  dispatch `ETHOS CI` with `rehearse_head`; rehearse again when the release head moves.
- Publish `dev`, then `main`, to each declared peer; qualify the release head on both Forges;
  create the signed annotated tag with `ethos land --release` and publish it.
- Build the published release on `main`, run the hosted journey, accept the release on the
  releasing host with `ethos release accept`, and install it as the host's global `ethos`.
- If the tag does not fall on the day the entry is dated, move the entry's date to the tag's day
  and say in `design.md` why it moved.
