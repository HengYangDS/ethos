## 1. Move

- [x] 1.1 Move `@fission-ai/openspec` to 2.2.0 in `package.json` and the npm lock; `npm ci`
  accepts the lock. Read 2026-11-29 at fa1ccfb58: `npm ci --ignore-scripts --offline` installs 415
  packages, OpenSpec 2.2.0 among them.
- [x] 1.2 Stop loading `readKeptSharedSkills` in the configuration bridge; the bridge's import
  check reports no missing name. Read 2026-11-29 at fa1ccfb58: 12 modules, 21 names, 0 missing.
- [x] 1.3 Update the 501-character archive-readiness case and the kept-skill portfolio case to
  2.2.0's results. Read 2026-11-29 at fa1ccfb58: the OpenSpec, skills and audit tests pass, 393 of
  393, with the model review's two additions (an unrouted package under a record; the archived
  requirement reached with the real CLI).
- [x] 1.4 Rebind the two audit acceptances to the moved lock (owner, 2026-11-29); the dependency
  audit passes. Read 2026-11-29 12:51: the audit's decision passes with reason
  `authorized_findings`, both records applied to glob 13.0.6 and minimatch 10.2.5, none
  unapproved or expired.

## 2. Supply and record

- [x] 2.1 Rebuild the CI supply image from the moved lock and bind its digest in
  `.config/ci/pipeline.cue`. Read 2026-11-29: GitHub run 46218189571 built it at 221a3cf0c and
  published `sha256:77f458aca05c…`; bound with its source commit, and the GitLab projection
  regenerated from the CI model.
- [x] 2.2 Write the Unreleased entry with the earlier refusal and the record's reading. Done in
  b083b9f78.

## 3. Verify

- [x] 3.1 Run the whole pre-check and the readiness tier at the lane head. Done when both pass;
  the full proof runs once, at the archived head, before the landing. Read 2026-11-29 at
  d625bd7b3: the whole pre-check passed at 13:19 (2,057 tests passed, 1 skipped, 0 findings) and
  the readiness tier at 13:20 (28 gates passing, none failing).
