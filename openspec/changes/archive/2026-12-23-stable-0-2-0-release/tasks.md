# Tasks

## 1. Release entry

- [x] 1.1 Move `VERSION` to `0.2.0` and turn `[Unreleased]` into the `0.2.0` entry, dated
      2026-12-23, the tag's day. Done when `VERSION` reads `0.2.0` and
      `changelog_errors(target="0.2.0")` returns `()`. Read at `c965bd46f`: `VERSION` is `0.2.0`,
      the entry is dated 2026-12-23, `changelog_errors(target="0.2.0")` returned `()`, and an empty
      `## [Unreleased]` heading stands above the entry.
- [x] 1.2 State every change the census found and name the DR-0053 waivers and the not-qualified
      journeys in the entry. Done when the census range `v0.2.0-beta.18..<release head>` has its
      lines, the entry names the two waived gate rows and the not-qualified journeys, and the diff
      against dev is `VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `docs/decisions/`,
      `package.json`, `package-lock.json`, `.config/ci/pipeline.cue`, the regenerated
      `.gitlab-ci.yml` and this Change's files only. Census at `4b011e6fa`:
      `v0.2.0-beta.18..4b011e6fa` is 22 commits (17 non-merge) with three Changes archived
      (`cli-surface`, `release-stable-version`, `source-budget-recheck-reading`); both
      `[Unreleased]` bullets are the `0.2.0` entry's `### Added` lines; the entry names the DR-0053
      waivers, the not-qualified journeys and the `css-select` override.
- [x] 1.3 Record what the release upgrades from. Done when `ethos lane upgrade-from --json` passes
      at the lane head after the `VERSION` commit against the committed
      `[release.upgrade_from]`, and the entry names the release with its counts. Read at
      `1d52fc5f4`: pass, 0 gaps; derived 0.2.0-beta.18, 0.2.0-beta.16 and 0.2.0-beta.15 as
      `attested-main`; 19 subjects (15 pin beta.18, 1 pins beta.16, 3 pin beta.15, 1 selects
      beta.18), 0 unread, 0 unrecorded; the binding records the three plus beta.17 and beta.14.
- [x] 1.4 Add DR-0053 and record it on DR-0048. Done when
      `docs/decisions/dr-0053-0-2-0-stable-release.md` exists, DR-0048 lists DR-0053 in
      `updated_by` with the applied mark, and `docs/decisions/README.md` has the DR-0053 row and
      DR-0048's updated list. Done at `c965bd46f`: the file exists, DR-0048 lists DR-0052 and
      DR-0053 with the applied mark, and the README rows read as required.
- [x] 1.5 Delete the known-defect entries whose repair ships here and name them. Done when no entry
      under `defects/` reads `state: "closed"`, every entry holds a non-empty `since`, and the entry
      names each deleted one with a count taken at the lane head. None deleted: 104 entries at
      `4b011e6fa`, none reads `state: "closed"`, each holds a non-empty `since`, and the entry names
      none.

## 2. Acceptance

- [x] 2.1 Read the lane's diff against `dev` with an independent review. Done when a reviewer that
      has not seen the lane covers every changed path and each of its comments has a verdict.
      Reviewed by the model review `review-4b011e6fa-6b54eefb0`: status complete, 1 code path,
      0 comments, 92,795 tokens, 0 warnings; `.config/ci/pipeline.cue` is `unread_by_kind` and the
      triage states the author's reading; `review-chain.py` exit 0.
- [x] 2.2 Pass the pre-check at the lane head: the repository's static checks and every test that
      reads a changed path. Done when none reports a finding on the committed head. Pre-check
      rsc-pc1 at `572df76df`: passed, 0 findings; 573 of 573 test files, 11,343 passed, 1 skipped,
      1 xfailed in 1,919 s (hardening/lane/proof/rsc-pc1.launch.out, ended 07:13:05).
- [x] 2.3 Run the copies run of DR-0029 at the candidate. Done when every governed tree the host
      reads was proved on a disposable clone, one ticket each, each blocked tree was proved again
      under its own runtime at the same head, no tree reports a gap its accepted runtime does not,
      and the entry prints the count of each gap code. Run `copies-20261223` (README.md sha256
      `8cadfb03d174093b47034aa63f7982ad722f0dc79bcf37d024329d6e3cd38ea1`): 19 clones proved,
      14 of 18 trees pass directly, di-effect passes 18/0, architecture-publisher 13/12,
      `ethos-film` 13/8 and filmkit 13/5 block as their controls do, openai-responses-proxy
      passes installed 10/0, web-ingestion-benchmark passes 16/0 in both forms; no new required
      gap or refusal; gap codes 32: gate_failed 11, gate_execution_not_proven 11,
      quality_obligation_unproven 6, gate_dependency_not_proven 4; read by session
      `local_1a975ba8` (record sha256
      `39ee13e3bacef99c69313f6b039f977e79e44f54dc8375a29da1a016b06aa6c7`), no blocking
      finding.

## Workflow follow-up

- Archive, the full proof at the archive head, land, publish both peers.
- Before the tag, a session other than this one reads the copies run's result (DR-0029).
- Both release-head qualifications, the conf of the tag with `PREV=v0.2.0-beta.18`, and the
  release-day job; if a landing follows the release head before the tag, the entry is read against
  the diff from the release head to the tag's head.
- The tag day is 2026-12-23, the day the acceptance chain completes (owner words 2026-12-22
  23:38:26, D-197; DR-0053).
