# Design

## Context

See the [proposal](proposal.md). The repository keeps released changelog sections as recorded
history; a fix that no released version carries belongs under `[Unreleased]`.

## Goals / Non-Goals

Goals:

- The entry sits under `[Unreleased]` `### Fixed`, and `0.2.0-beta.17` stays as released.

Non-Goals:

- Changing any other file or release entry.

## Decisions

1. One Change of its own rather than an edit under the archived Change's authority: the archive
   authority covers only the archive commit's paths, and the gate's next action for any other path
   is a new Change.

## Risks / Trade-offs

- None to behaviour; the change is documentation only.
