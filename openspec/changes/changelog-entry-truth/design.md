# Design

## Context

The tag `v0.2.0-beta.14` is at `d379cb3d8` (created 2026-12-07 13:45:45 +0800). Five commits landed
after it, `91a35f216..77c197924`, closing `release-tag-argument-removal`: `ethos land --release` lost
`--tag`, the release request carries no tag field, `release_selection_command` stops rendering it,
and the shipped policy file `.config/ci/pipeline.cue` moved. `[Unreleased]` at `dev` is empty, and the
archived Change carried no CHANGELOG task, so nothing was written.

The entry dates of the two releases before this one are the day of their tag: `beta.12` and its tag on
2026-11-28, `beta.13` and its tag on 2026-12-05. `beta.14`'s entry says 2026-12-08 although its tag
and its release day are 2026-12-07.

## Goals / Non-Goals

**Goals.** Make `[Unreleased]` state the breaking change, and date `[0.2.0-beta.14]` with its tag day.

**Non-Goals.** Rewriting any other entry, changing a released entry's content beyond its date, or
changing product behaviour. A gate that would refuse a product Change without a CHANGELOG line is not
built here.

## Decisions

**One `Removed` bullet, marked breaking.** Keep a Changelog puts a removed interface under `Removed`,
and this repository marks a break inline as `**BREAKING**`, as the `beta.14` interpreter line does.
The bullet states the interface, the rule that replaces it, the three build call sites that follow it,
and what an adopter who still passes the option meets.

**The date follows the tag.** A date that runs a day ahead of the tag it names is a transcription
error, not a decision: the record's own release day ran 13:45 to 14:33 on 2026-12-07.

**No new gate.** The census that found this is the release preparation's step, and a Change's task
list is where a CHANGELOG obligation belongs. Adding a check would be a second authority over a rule
that already has one.

## Risks / Trade-offs

**A released entry's date changes.** A reader who cited 2026-12-08 sees another day. The tag object
and the release receipt are the authority, and both say 2026-12-07.

**The `[Unreleased]` bullet duplicates the archived Change's proposal.** It does: a changelog is the
reader's carrier of a change, and the Change is the author's.
