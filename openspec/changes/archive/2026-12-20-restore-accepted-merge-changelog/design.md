# Design

## Context

See the [proposal](proposal.md). Both sides of the merge insert a bullet under `[Unreleased]`
`### Fixed` in `CHANGELOG.md`: the lane adds the `ethos lane restore-accepted` entry, and
`7c1c5d992` on `dev` adds the gate input-key entry.

## Goals / Non-Goals

Goals:

- Both bullets stay under `[Unreleased]` `### Fixed`, each once, in the order the merge presents
  them.

Non-Goals:

- Changing either bullet's text or moving it to another section.

## Decisions

1. Keep both bullets in conflict order. Git's merge lists the lane's bullet first and the
   candidate's second; that order makes no claim about importance and leaves both texts unchanged.

## Risks / Trade-offs

- None to behaviour; the change is documentation only.
