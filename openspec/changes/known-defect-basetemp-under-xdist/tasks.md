# Tasks

## 1. Entry

- [ ] 1.1 Add `defects/basetemp-inside-the-checkout-kills-xdist-workers.md` in the YAML front matter
      form, naming `v0.2.0-beta.7` as `since`. Done when the file carries the four fields, its
      `since` tag resolves, and no line passes 100 columns.
- [ ] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the documentation
      gates pass on the head.

## Workflow follow-up

- The repair goes to whichever Change next owns `tests/conftest.py`'s first check: move the refusal
  so the controller, not each worker, ends the session with it.
