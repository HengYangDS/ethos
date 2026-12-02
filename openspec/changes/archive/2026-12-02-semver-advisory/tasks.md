# Tasks

## 1. Supply

- [x] 1.1 Declare `semver>=3.2.0` in `pyproject.toml` and re-resolve the Python lock with the locked
      uv under the repository's configuration. Done when the lock holds one `semver` entry, 3.2.0,
      no entry of another dependency changes, the lock's options and markers are unchanged and
      `uv lock --check` passes. Read 2026-12-02 at b64a280e4: against 7a2737367, the commit before
      the move, two of the lock's 119 package entries differ: `semver`, which goes from 3.1.2 to
      3.2.0 with its sdist and its wheel, and the project's own entry, whose recorded requirement
      becomes `semver>=3.2.0`; the lock holds one `semver` entry, and its options, its markers and
      every other top-level key are equal; `uv lock --check` passes on that lock.
- [x] 1.2 Rebuild the CI supply image from the moved lock and bind its digest and source commit in
      `.config/ci/pipeline.cue`. Done when the GitLab projection is regenerated from the CI model,
      the projection check passes and the architecture tests that read the binding pass. Read
      2026-12-02 at b64a280e4: GitHub run 46754077272 built the image from e636be3ac and published
      `sha256:1818af73...ed4d8`; 5f491e007 bound that digest and that source commit and regenerated
      the projection, which carried the digest on its five image lines, and the 41 architecture test
      files passed on it, the two that read the binding among them. The Change `tar-advisory` then
      moved the npm lock and bound the image again in its task 1.3; for that binding, which the head
      holds, the projection check answers `pass conforming`.

## 2. Record

- [x] 2.1 Record the move under Security in `[Unreleased]`. Done when the changelog validates. Read
      2026-12-02 at b64a280e4: the release reader's `changelog_errors` returns no error;
      `[Unreleased]` records the move under Security; the gates `markdown-lint`, `prose` and
      `markdown-links` pass alone, and the readiness tier passes with 28 gates and none failing.

## 3. Verify

- [x] 3.1 Run the dependency audit on the moved lock. Done when its Python check reports no finding.
      Read 2026-12-02 at b64a280e4: the dependency audit's Python check exits 0 with no finding, and
      the audit's decision is pass with 0 unapproved findings.
- [x] 3.2 Run the pre-check at the lane head. Done when it passes; the full proof runs once, at the
      archived head, before the landing. Read 2026-12-02 at b64a280e4: the whole pre-check passes
      with 0 findings (521 of 521 test files selected, 10,163 tests passed, 1 skipped, 07:31 to
      08:06), and the readiness tier passes under its host ticket with 28 gates passing and none
      failing (08:11 to 08:12).
