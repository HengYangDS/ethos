# Tasks

## 1. Supply

- [x] 1.1 Override tar with 8.0.4 in `package.json` and re-resolve the product lock with the locked
      npm. Done when the lock's `node_modules/tar` is 8.0.4 with its registry integrity, the lock
      loses only the four entries that tar 7 alone required, no entry of npm's bundle changes, and
      `npm ci` accepts the lock. Read 2026-12-02 at b64a280e4: `package.json` overrides tar with
      8.0.4. Against 5f491e007, the commit before the move, the lock goes from 563 entries to 559:
      one entry differs, `node_modules/tar`, which holds 8.0.4 with the integrity that the registry
      gives for it, and four leave, `@isaacs/fs-minipass`, `chownr`, `minizlib` and `yallist`, which
      only entries of npm's bundle still require; the 147 entries under `node_modules/npm/` are
      equal. `npm ci --ignore-scripts` installs 411 packages from the lock in the lane's bootstrap
      and, offline, in the image build of GitHub run 46760707744 on Linux ARM64.
- [x] 1.2 Rebind the two acceptances to the moved lock and bring the known-defect entry for the
      copies that npm bundles up to date. Done when the dependency audit passes on the moved lock
      with no unapproved finding, approves the two accepted findings, reports the three findings in
      npm's bundle that have no record as unfixed upstream, and the tests of the committed records
      pass. Read 2026-12-02 at b64a280e4: the dependency audit's decision is pass with 2 approved
      findings, 3 subjects reported as unfixed upstream and 0 unapproved;
      `tests/unit/ci/dependency_audit` passes, 138 of 138; the known-defect entry names the two
      accepted advisories and the three that have no record.
- [x] 1.3 Rebuild the CI supply image from the moved lock and bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the GitLab projection is regenerated from the CI model,
      the projection check passes and the architecture tests that read the binding pass. Read
      2026-12-02 at b64a280e4: GitHub run 46760707744 built the image from d8e388493 and published
      `sha256:e144bddc...aa716`; `.config/ci/pipeline.cue` binds that digest and that source commit,
      the projection carries the digest on its five image lines, the projection check answers
      `pass conforming`, and the 41 architecture test files pass, the two that read the binding
      among them.

## 2. Record

- [x] 2.1 Record the override under Security in `[Unreleased]` and bring its lines on the two
      acceptances up to date. Done when the changelog validates. Read 2026-12-02 at b64a280e4: the
      release reader's `changelog_errors` returns no error; `[Unreleased]` records the override
      under Security and says that the two acceptances follow the lock to this override with the
      same expiry and that three advisories that name copies in npm's bundle have no acceptance; the
      gates `markdown-lint`, `prose` and `markdown-links` pass alone, and the readiness tier passes
      with 28 gates and none failing.

## 3. Verify

- [x] 3.1 Run OpenSpec on tar 8.0.4, and `tar.x` with the options of the one tar call of `skills`.
      Done when `openspec config list`, which loads tar, succeeds from an installation of the moved
      lock and `tar.x` extracts a fixture archive to the files that tar 7.5.24 extracts. Read
      2026-12-02 at b64a280e4: in an installation of the lock that the head holds,
      `openspec --version` gives 2.2.0 and `openspec config list --json` exits 0 and loads tar
      8.0.4, counted by a load hook; `tar.x` with the options of the call in `skills` extracts a
      fixture archive, gzipped and plain, to the same two directories and two files under tar 7.5.24
      and under tar 8.0.4, and under both leaves out its link entry.
- [x] 3.2 Run the pre-check at the lane head. Done when it passes; the full proof runs once, at the
      archived head, before the landing. Read 2026-12-02 at b64a280e4: the whole pre-check passes
      with 0 findings (521 of 521 test files selected, 10,163 tests passed, 1 skipped, 07:31 to
      08:06), and the readiness tier passes under its host ticket with 28 gates passing and none
      failing (08:11 to 08:12).
