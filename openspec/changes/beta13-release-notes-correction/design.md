# Design

## Context

The tag `v0.2.0-beta.13` points at `67e87340b`, the head the supply move reached; the changelog at
that commit holds the 0.2.0-beta.13 section written before the move's final step and the step's own
entry under `[Unreleased]`. The hosted release page was generated from the former, and the adopter
journey and read-back that follow a release did not run that day (reported by the product-build
session on 2026-12-05), so nothing compared the page with the tag.

## Goals / Non-Goals

Goals: the changelog no longer presents the intermediate step as the released state; the entry the
tag contains sits in its release; the defect and its cause are recorded where the repository keeps
known defects.

Non-goals: a check that a release page agrees with its tag, a rewrite of the released section, and
the general no-hard-coding rule. Each needs its own Change.

## Decisions

1. Correct by errata, not by rewriting the released section. The changelog's declared preamble says
   historical entries preserve recorded changes and dates; the published page keeps its text and
   carries the appended correction, so a reader of either sees what was said and what is true.
2. Move the three entries the tag contains into the 0.2.0-beta.13 section. Moving places a
   recorded change in the release that contains it; leaving them in `[Unreleased]` would have the
   next release announce changes it does not make.
3. State only values read at the tag: OpenSpec 2.3.0, `skills` 1.9.0, the `tar` 8.0.4 override. The
   correction does not restate package counts, which the tag's lock owns and which drift.
4. No check here. A gate that compares a release page with its tag belongs with the no-hard-coding
   rule; this Change repairs the record only.

## Risks / Trade-offs

- The correction entry carries a version that a later release could change; it is phrased as what
  `v0.2.0-beta.13` records, not as the current version, so a later move does not falsify it.
- Moving an entry edits the `[Unreleased]` list; a reader who has it quoted elsewhere sees it move,
  which is why the entry keeps its text verbatim.

## Migration

None. No consumer reads the changelog as data.
