# Tasks

## 1. Supply

- [ ] 1.1 Override tar with 8.0.4 in `package.json` and re-resolve the product lock with the locked
      npm. Done when the lock's `node_modules/tar` is 8.0.4 with its registry integrity, the lock
      loses only the four entries that tar 7 alone required, no entry of npm's bundle changes, and
      `npm ci` accepts the lock.
- [ ] 1.2 Rebind the two acceptances to the moved lock and bring the known-defect entry for the
      copies that npm bundles up to date. Done when the dependency audit passes on the moved lock
      with no unapproved finding, approves the two accepted findings, reports the three findings in
      npm's bundle that have no record as unfixed upstream, and the tests of the committed records
      pass.
- [ ] 1.3 Rebuild the CI supply image from the moved lock and bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the GitLab projection is regenerated from the CI model,
      the projection check passes and the architecture tests that read the binding pass.

## 2. Record

- [ ] 2.1 Record the override under Security in `[Unreleased]` and bring its lines on the two
      acceptances up to date. Done when the changelog validates.

## 3. Verify

- [ ] 3.1 Run OpenSpec on tar 8.0.4, and `tar.x` with the options of the one tar call of `skills`.
      Done when `openspec config list`, which loads tar, succeeds from an installation of the moved
      lock and `tar.x` extracts a fixture archive to the files that tar 7.5.24 extracts.
- [ ] 3.2 Run the pre-check at the lane head. Done when it passes; the full proof runs once, at the
      archived head, before the landing.
