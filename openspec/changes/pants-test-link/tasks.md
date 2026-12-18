# Tasks: the Pants test-goal source link

## 1. Repair the link

- [ ] 1.1 `docs/research/foundations/execution.md` names
      `https://www.pantsbuild.org/2.33/docs/python/goals/test` without the trailing slash; verify
      the address answers 200 and the slashed form 404, and that the `external-links` gate run
      locally reports no error on the page.

## 2. Verify the batch

- [ ] 2.1 The Markdown checks of `commit-change.zsh` (width, spacing, `ethos lane format --check`,
      Vale) pass on the changed page, and the architecture tests pass on the lane's content.

## Workflow follow-up

- The Change is archived and the full proof passes on the archived head. It is no task box: a box
  that only the proof can tick would keep the Change from its archive.
