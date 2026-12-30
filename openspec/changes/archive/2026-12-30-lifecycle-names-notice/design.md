# Design

## Context

See proposal.md. The 0.2.0 release entry and the command reference say nothing about the Work
Lane lifecycle commands' names, and the named surface batch after 0.2.0 merges them into one
public reconciler and changes them. The page `docs/reference/commands.md` is generated from the
command catalog, so its mark is the catalog's group help, not an edit of the page.

## Goals / Non-Goals

One sentence in the release entry names the thirteen lifecycle commands and states that their
names carry no compatibility promise in 0.2.0, and that a result's `next_action` is the
supported way to continue. One sentence in the `lane` group's help carries the same promise to
the generated page. No command, argument or verdict changes.

## Decisions

- Name the commands in the release entry itself, so a reader of the changelog alone knows which
  names may change.
- Mark them through the catalog's `lane` group help; the generated page then carries the mark,
  and no hand edit of the page exists to drift.

## Risks / Trade-offs

- [A reader takes the sentence as a promise that 0.2.0's names stay] → the sentence names the
  batch that changes them and the supported way to continue.

## Migration Plan

None. Documentation and help text only.
