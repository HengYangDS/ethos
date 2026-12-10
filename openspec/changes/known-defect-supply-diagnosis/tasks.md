# Tasks

## 1. Entry

- [x] 1.1 Add `defects/openspec-missing-names-a-supply-lock-mismatch.md` in the YAML front matter
      form, naming `v0.2.0-beta.1` as `since`. Done when the file parses with the four fields, its
      `since` tag resolves, and no line passes 100 columns. Done: `2431e2192`; the four fields are
      present, `git tag -l v0.2.0-beta.1` resolves, and no line passes 100 columns.
- [x] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased → Changed). Done when the documentation
      gates pass on the head. Done: `2431e2192`; `markdown-lint` and `lane format --check` pass on
      the head.
