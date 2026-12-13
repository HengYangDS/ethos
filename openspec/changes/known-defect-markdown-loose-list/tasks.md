# Tasks

## 1. Entry

- [x] 1.1 Add `defects/markdown-list-rule-unstable-under-prettier.md` in the YAML front matter form,
      naming `v0.2.0-beta.10` as `since`. Done when the file carries the four fields, its `since`
      tag resolves, and no line passes 100 columns.
      Done in `5f450f29d`: the front matter holds `title`, `state`, `since` and `workaround`;
      `v0.2.0-beta.10` resolves to `0b16893b8`; no line of the entry passes 100 columns.
- [x] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the documentation
      gates pass on the head.
      The line is in `5f450f29d`. On head `894e70697`, `ethos prove --gate <gate> --change
      known-defect-markdown-loose-list --host --execute` passed for `docs-registry`,
      `markdown-links`, `markdown-lint`, `openspec`, `prose` and `schemas`; a host observation,
      not a proof Attestation.

## Workflow follow-up

- Tell 项目分析与优化 when the entry lands, and again when the repair is scheduled.
- Ask the shared rules' owner which side gives way for a fence in a loose list item.
