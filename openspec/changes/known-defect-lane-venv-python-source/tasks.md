# Tasks

## 1. Entry

- [ ] 1.1 Add `defects/lane-venv-on-a-non-relocatable-python.md` in the YAML front matter form,
      naming `v0.2.0-alpha.5` as `since`. Done when the file carries the four fields, its `since`
      tag resolves, and no line passes 100 columns.
- [ ] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the documentation
      gates pass on the head.

## Workflow follow-up

- The repair goes to whichever Change next owns a lane's environment supply: build the venv on an
  admitted interpreter, or refuse at the point the environment is asked for, and make the
  install-smoke refusal name the venv's base.
