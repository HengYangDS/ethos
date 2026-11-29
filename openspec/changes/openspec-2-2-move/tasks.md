## 1. Move

- [ ] 1.1 Move `@fission-ai/openspec` to 2.2.0 in `package.json` and the npm lock; `npm ci`
  accepts the lock.
- [ ] 1.2 Stop loading `readKeptSharedSkills` in the configuration bridge; the bridge's import
  check reports no missing name.
- [ ] 1.3 Update the 501-character archive-readiness case and the kept-skill portfolio case to
  2.2.0's results.
- [ ] 1.4 Remove the two audit acceptances that bind the old lock; the dependency audit passes.

## 2. Supply and record

- [ ] 2.1 Rebuild the CI supply image from the moved lock and bind its digest in
  `.config/ci/pipeline.cue`.
- [ ] 2.2 Write the Unreleased entry with the earlier refusal and the record's reading.

## 3. Verify

- [ ] 3.1 Readiness passes and the full proof passes on the lane's head.
