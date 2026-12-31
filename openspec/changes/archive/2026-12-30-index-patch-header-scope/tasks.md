# Tasks

## 1. Reader

- [x] 1.1 Take a patch's old and new path only from header lines, between `diff --git` and the
      first hunk, or from Git's own summary; add regressions for a removed line that begins
      `-- `, an added line that begins `++ `, a rename, a new file and a deleted file.
      (In `a715e60b6`; refused at the release head of 2026-11-16 and admitted at the lane head,
      as the proposal records.)
- [x] 1.2 Name the repair under Fixed in the 0.2.0-beta.11 entry.
      (CHANGELOG.md 0.2.0-beta.11, Fixed: "A line of content that begins like a file line
      moves no path either".)

## Workflow follow-up

Archive and full proof are run by the landing workflow, not ticked here.
