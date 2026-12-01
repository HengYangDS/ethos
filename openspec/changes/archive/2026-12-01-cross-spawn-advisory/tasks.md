# Tasks

## 1. Supply

- [x] 1.1 Override cross-spawn with 7.1.2 in `package.json` and re-resolve the product lock with the
      locked npm. Done when the lock holds one `node_modules/cross-spawn` 7.1.2 with its registry
      integrity, no other lock entry changes, and `npm ci` accepts the lock. Read 2026-12-01 at
      07af280a0: against accepted dev e930e620f, 1 of the lock's 563 entries differs,
      `node_modules/cross-spawn`, which is the lock's only cross-spawn entry and holds 7.1.2 with a
      registry integrity; `npm ci --ignore-scripts` with the locked npm 12.2.3 installs 415 packages
      from the committed lock in a scratch directory and exits 0.
- [x] 1.2 Rebind the two acceptances to the moved lock and bring the known-defect entry for the
      copies that npm bundles up to date. Done when the dependency audit passes on the moved lock
      with no unapproved finding, approves the two accepted findings, reports the third finding in
      npm's bundle as unfixed upstream, and the tests of the committed records pass. Read 2026-12-01
      at 07af280a0: the dependency audit's decision is pass with 2 approved findings, 1 subject
      reported as unfixed upstream and 0 unapproved; `tests/unit/ci/dependency_audit` passes, 138 of
      138.
- [x] 1.3 Declare the repository's two environments in the quality fixture and relock it with the
      locked uv. Done when `uv lock --check` passes, the lock names no Windows wheel and no
      colorama, every other version is unchanged, and the fixture lock tests pass. Read 2026-12-01
      at 07af280a0: the fixture declares the repository's two environments and `uv lock --check`
      passes for it; against accepted dev its lock loses colorama, changes the version of none of
      its other 10 packages and names no Windows wheel;
      `tests/architecture/test_quality_fixture_lock.py`, which holds the fixture's versions to the
      repository's and its environments to the declared ones, passes in the whole pre-check.
- [x] 1.4 Rebuild the CI supply image from the moved locks and bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the GitLab projection is regenerated from the CI model
      and the projection check passes. Read 2026-12-01 at 07af280a0: GitHub run 46624943711 built
      the image from 0c3e8b127 and published `sha256:8f00b448...72881`; `.config/ci/pipeline.cue`
      binds that digest and that source commit, and the projection check reports conforming.

## 2. Record

- [x] 2.1 Record the override under Security in `[Unreleased]` and correct its line on the two
      acceptances. Done when the changelog validates. Read 2026-12-01 at 07af280a0: the release
      reader's `changelog_errors` reports no error for the file; `[Unreleased]` records the override
      under Security and says that the two acceptances follow the lock with the same expiry and that
      the third advisory has none; the readiness tier's Markdown, prose and link gates pass.

## 3. Verify

- [x] 3.1 Run the whole pre-check and the readiness tier at the lane head. Done when both pass; the
      full proof runs once, at the archived head, before the landing. Read 2026-12-01 at 07af280a0:
      the whole pre-check passes with 0 findings (520 of 520 test files selected, 10,154 tests
      passed, 1 skipped, 19:57 to 20:42), and the readiness tier passes under its host ticket with
      28 gates passing and none failing (20:55 to 20:56).
