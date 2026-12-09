# Design

## Context

See proposal.md - Why. `tools/ci/supply_image.py` compares each manifest input's hash with the bound
source commit's, and `ci-projection` refuses a stale binding before any GitLab job runs.

## Goals / Non-Goals

- Goal: the binding names an image whose manifest inputs equal the lane head's files.
- Non-goal: the Dockerfile's contents, the image's tag scheme, or any other lock entry.

## Decisions

- **Bind the digest from a dispatch on the proposal ref, not on dev.** Dev cannot carry the lane head
  before its landing; the build job admits a `proposal/` ref for exactly this reason.
- **Rebuild rather than bind the older image.** Its manifest covers the lock, and the lock is what
  moved.

## Risks / Trade-offs

- [The dispatch ran on a ref that moves later] → the binding names the exact commit it was built
  from, and the projection check compares that commit's inputs, not the ref.

## Migration Plan

Land with this Change; rollback is a revert of the two bindings and the projection.
