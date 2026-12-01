# Tasks

## 1. Supply

- [ ] 1.1 Override cross-spawn with 7.1.2 in `package.json` and re-resolve the product lock with
      the locked npm. Done when the lock holds one `node_modules/cross-spawn` 7.1.2 with its
      registry integrity, no other lock entry changes, and `npm ci` accepts the lock.
- [ ] 1.2 Rebind the two acceptances to the moved lock and bring the known-defect entry for the
      copies that npm bundles up to date. Done when the dependency audit passes on the moved lock
      with no unapproved finding, approves the two accepted findings, reports the third finding in
      npm's bundle as unfixed upstream, and the tests of the committed records pass.
- [ ] 1.3 Declare the repository's two environments in the quality fixture and relock it with the
      locked uv. Done when `uv lock --check` passes, the lock names no Windows wheel and no
      colorama, every other version is unchanged, and the fixture lock tests pass.
- [ ] 1.4 Rebuild the CI supply image from the moved locks and bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the GitLab projection is regenerated from the CI model
      and the projection check passes.

## 2. Record

- [ ] 2.1 Record the override under Security in `[Unreleased]` and correct its line on the two
      acceptances. Done when the changelog validates.

## 3. Verify

- [ ] 3.1 Run the whole pre-check and the readiness tier at the lane head. Done when both pass; the
      full proof runs once, at the archived head, before the landing.
