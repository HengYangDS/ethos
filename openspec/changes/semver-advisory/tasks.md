# Tasks

## 1. Supply

- [ ] 1.1 Declare `semver>=3.2.0` in `pyproject.toml` and re-resolve the Python lock with the
      locked uv under the repository's configuration. Done when the lock holds one `semver` entry,
      3.2.0, no other package's entry changes, the lock's options and markers are unchanged and
      `uv lock --check` passes.
- [ ] 1.2 Rebuild the CI supply image from the moved lock and bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the GitLab projection is regenerated from the CI model
      and the projection check passes.

## 2. Record

- [ ] 2.1 Record the move under Security in `[Unreleased]`. Done when the changelog validates.

## 3. Verify

- [ ] 3.1 Run the dependency audit on the moved lock. Done when its decision is pass, with the two
      approved findings that `dev` holds and no unapproved one.
- [ ] 3.2 Run the pre-check at the lane head. Done when it passes; the full proof runs once, at the
      archived head, before the landing.
