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

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.
- [ ] 2.3 Archive and prove. Done when the Change is archived, a full proof at the archived
      head (`ethos prove --execute --full --expect-head <HEAD>`) passes, the head lands,
      closeout passes and the accepted root is bootstrapped.
- [ ] 2.4 Rehearse the release build on GitHub before the landing: publish the lane's proposal ref
      and dispatch `ETHOS CI` with `rehearse_head`. Done when the `release rehearsal` job passes.
- [ ] 2.5 Publish `dev`, then `main`, to each declared peer with `ethos publish --probe-remote`.
      Done when both peers match the accepted head.
- [ ] 2.6 Qualify the release head on both Forges, create the signed annotated tag with
      `ethos land --release` and publish the tag. Done when both qualifications pass and the tag
      is on both peers.
- [ ] 2.7 Build the published release on `main`, run the hosted journey, accept the release on the
      releasing host and install it as the host's global `ethos`. Done when the release assets
      are published and verified, the journey passes, the acceptance is recorded and the global
      `ethos` is the released version.
