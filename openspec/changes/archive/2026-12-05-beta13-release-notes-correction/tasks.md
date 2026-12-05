# Tasks

## 1. Correct the record

- [x] 1.1 Append a dated correction to the published 0.2.0-beta.13 release page, original text
      kept. Done when a re-read shows the correction present and the original prefix unchanged
      (19,191 to 19,672 bytes, read back 2026-12-05).
- [x] 1.2 Add the `Fixed` entry under `[Unreleased]` and move the three entries the tag contains
      into the 0.2.0-beta.13 section. Done when `prettier --check` accepts `CHANGELOG.md` and
      every bullet that the tag's and dev's `[Unreleased]` sections hold appears in the file.
- [x] 1.3 Add `defects/beta13-release-notes-state-an-intermediate-supply-step.md`. Done when the
      entry names the tag, the measured difference and the workaround.

## 2. Verify

- [x] 2.1 `openspec validate beta13-release-notes-correction --strict` passes.
- [x] 2.2 `git diff` of the commit shows no product file and no test touched.
