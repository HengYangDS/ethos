# Tasks

## 1. Entry

- [ ] 1.1 Add `defects/git-quoted-path-refused-as-changed-paths-invalid.md` in the YAML front matter
      form, naming `v0.2.0-alpha.5` as `since`. Done when the file carries the four fields, its
      `since` tag resolves, and no line passes 100 columns.
- [ ] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the documentation
      gates pass on the head.

## Workflow follow-up

- The repair goes to a Change of its own: ask Git for NUL-delimited output (`-z`) in
  `committed_change_paths`, `dirty_provenance` and `working_content_changed`, and read
  `_dirty_entries` from NUL-delimited records (rename pairs included).
