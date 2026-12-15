# Tasks

## 1. Entry

- [x] 1.1 Add `defects/basetemp-inside-the-checkout-kills-xdist-workers.md` in the YAML front matter
      form, naming `v0.2.0-beta.7` as `since`. Done when the file carries the four fields, its
      `since` tag resolves, and no line passes 100 columns.
      Done in `313161a17`: the entry holds `title`, `state`, `since` and `workaround`;
      `v0.2.0-beta.7` contains the guard's commit `e46958af3`; no line passes 100 columns.
- [x] 1.2 Add the changelog line (`CHANGELOG.md`, Unreleased, Changed). Done when the documentation
      gates pass on the head.
      The line is in `313161a17`. On that head, single gates `docs-registry`, `markdown-links`,
      `markdown-lint`, `openspec`, `prose` and `schemas` passed under `--host --execute`; a host
      observation, not a proof Attestation.

## Workflow follow-up

- The repair goes to whichever Change next owns `tests/conftest.py`'s first check: move the refusal
  so the controller, not each worker, ends the session with it.
