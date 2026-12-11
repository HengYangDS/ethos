# Tasks

## 1. Entry

- [x] 1.1 Add `defects/shared-ref-intent-refuses-an-unrelated-deletion.md` in the YAML front matter
      form, naming `v0.2.0-alpha.5` as `since`. Done when the file carries the four fields, its
      `since` tag resolves, and no line passes 100 columns.
      Done 2026-12-11 in `6c08b7a71`, its line width corrected in the commit that ticks this task:
      the front matter holds `title`, `state`, `since` and `workaround`; `v0.2.0-alpha.5` resolves to
      `8b767232b`; no line of the entry passes 100 characters; `lane format` reads it unchanged.
- [ ] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased → Changed). Done when the documentation
      gates pass on the head.
      The line is in `6c08b7a71` and `lane format` reads `CHANGELOG.md` unchanged. The documentation
      gates have not run: the lane has no environment of its own, and on 2026-12-11 16:5x the host's
      memory pressure read 2, so no environment was built.
