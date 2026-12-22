# Tasks

## 1. Release entry

- [ ] 1.1 Move `VERSION` to `0.2.0` and turn `[Unreleased]` into the `0.2.0` entry, dated
      2026-12-23, the tag's day. Done when `VERSION` reads `0.2.0` and
      `changelog_errors(target="0.2.0")` returns `()`.
- [ ] 1.2 State every change the census found and name the DR-0053 waivers and the not-qualified
      journeys in the entry. Done when the census range `v0.2.0-beta.18..<release head>` has its
      lines, the entry names the two waived gate rows and the not-qualified journeys, and the diff
      against dev is `VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `docs/decisions/` and this
      Change's files only.
- [ ] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts.
- [ ] 1.4 Add DR-0053 and record it on DR-0048. Done when
      `docs/decisions/dr-0053-0-2-0-stable-release.md` exists, DR-0048 lists DR-0053 in
      `updated_by` with the applied mark, and
      `docs/decisions/README.md` has the DR-0053 row and DR-0048's updated list.
- [ ] 1.5 Delete the known-defect entries whose repair ships here and name them. Done when no entry
      under `defects/` reads `state: "closed"`, every entry holds a non-empty `since`, and the entry
      names each deleted one with a count taken at the lane head.

## 2. Acceptance

- [ ] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
- [ ] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head.
- [ ] 2.3 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.18`, and the
  release-day job; if a landing follows the release head before the tag, the entry is read against
  the diff from the release head to the tag's head.
- The tag day is 2026-12-23, the day the acceptance chain completes (owner words 2026-12-22
  23:38:26, D-197; DR-0053).
