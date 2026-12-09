# Design

## Context

See proposal.md - Why. The lock is written by `mise lock`, which reads the build from the Python
plugin's release index; the four rows are its output, not hand-written text.

## Goals / Non-Goals

- Goal: the lock names build 20261201 on every platform it already declares, and nothing else in
  it moves.
- Non-goal: other tools in the lock, the platform list, or the build of the released runtime.

## Decisions

- **Regenerate the Python rows with `mise lock python`, not by editing URLs.** Mise records the
  checksum and the provenance with the URL; an edit by hand could pair a URL with the wrong
  checksum. The alternative, `mise lock` for every tool, would also move tools this Change does
  not admit.
- **Build 20261201, not 20261208.** The newer build was published on 2026-12-09 and has not been
  out for a week; the fleet aligns on one build for the 2026-12-14 supply wave.

## Risks / Trade-offs

- [The regenerated rows pick another build than 20261201] → read the four URLs after the lock and
  compare each checksum with the release's published digest before the commit.
- [Mise safe mode refuses a lock URL it did not write] → the check runs through the repository's
  own `mise` and its own proof, which install from the lock.

## Migration Plan

Land through the lane like any supply change. Rollback is a revert of the lock rows.
