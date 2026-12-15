# Tasks

## 1. Entry

- [x] 1.1 Add `defects/lane-venv-on-a-non-relocatable-python.md` in the YAML front matter form,
      naming `v0.2.0-alpha.5` as `since`. Done when the file carries the four fields, its `since`
      tag resolves, and no line passes 100 columns.
      Done in `c5a3706b0`: the entry holds `title`, `state`, `since` and `workaround`;
      `v0.2.0-alpha.5` contains the check's commit `7afcae125`; no line passes 100 columns.
- [x] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the documentation
      gates pass on the head.
      The line is in `c5a3706b0`. On that head, single gates `docs-registry`, `markdown-links`,
      `markdown-lint`, `openspec`, `prose` and `schemas` passed under `--host --execute`; a host
      observation, not a proof Attestation.

## Workflow follow-up

- The repair goes to whichever Change next owns a lane's environment supply: build the venv on an
  admitted interpreter, or refuse at the point the environment is asked for, and make the
  install-smoke refusal name the venv's base.
