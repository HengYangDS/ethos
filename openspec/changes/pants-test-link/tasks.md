# Tasks: the Pants test-goal source link

## 1. Repair the link

- [x] 1.1 `docs/research/foundations/execution.md` names
      `https://www.pantsbuild.org/2.33/docs/python/goals/test` without the trailing slash; verify
      the address answers 200 and the slashed form 404, and that the `external-links` gate run
      locally reports no error on the page.
      Done in `284c7aa59`: the slashless address answered 200 and the slashed one 404 on
      2026-12-19 05:25:33; `external_links_report` on the lane read 896 links, 0 errors.

## 2. Verify the batch

- [x] 2.1 The Markdown checks of `commit-change.zsh` (width, spacing, `ethos lane format --check`,
      Vale) pass on the changed page, and the architecture tests pass on the lane's content.
      `commit-change.zsh` passed width, spacing, format and Vale on 05:50; `arch-tests.zsh ptl2`
      passed all 45 files on content `6ddb5100` (stamp 05:49:32).

## Workflow follow-up

- The Change is archived and the full proof passes on the archived head. It is no task box: a box
  that only the proof can tick would keep the Change from its archive.
