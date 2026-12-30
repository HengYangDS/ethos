# Design

## Context

See proposal.md. `unified_patch_changes` in `adapters/repo/git_patch.py` took a patch's paths
from Git and then walked every line of the patch, so a removed line whose content begins `-- `
or an added line whose content begins `++ ` replaced a path. The repair landed in
`a715e60b6` as the `postimage-workspace` row of the 0.2.0-beta.11 batch.

## Goals / Non-Goals

The reader takes a path only from the lines between an entry's `diff --git` line and its first
hunk, and knows a creation or a deletion by its mode line. Paths from Git's own summary stay.
The index pre-check no longer refuses a patch whose content lines look like headers. Nothing
else changes.

## Decisions

- Read names from header lines alone (`_header_lines`); content lines move no path.
- Keep Git's reading of modes from `git apply --summary`.

## Risks / Trade-offs

- [A patch tool that rewrites headers into another shape] → the reader follows the unified diff
  Git writes; Git's own summary reading stays the backstop.

## Migration Plan

None. Narrower refusal only.
