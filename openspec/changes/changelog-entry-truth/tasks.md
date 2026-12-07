# Tasks

## 1. The record

- [x] 1.1 Add to `[Unreleased]` a `Removed` bullet marked `**BREAKING**` that states the loss of
      `--tag`, the derived tag, the three build call sites and what an adopter meets. Done when a
      reader of `[Unreleased]` learns the breaking change without opening the archived Change.
- [x] 1.2 Date `[0.2.0-beta.14]` 2026-12-07, its tag's day. Done when the entry and
      `git tag -l --format='%(creatordate:iso-local)' v0.2.0-beta.14` name the same day.

## 2. Acceptance

- [x] 2.1 Run the repository's light checks on the committed head. Done when Prettier, Vale,
      markdownlint and `openspec validate changelog-entry-truth --strict` pass.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing admits it.
- The census that found the missing line is written in
  `build/runtime/work/hardening/lane/due/beta-15-release.md`, which the next release's preparation
  reads.
