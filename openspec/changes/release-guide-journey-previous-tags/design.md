# Design

## Context

Owner dispatch of 2026-12-26 08:34: the f-step journey dispatch failed with
`release_journey_previous_invalid:0.2.0` because the guide did not state the `v` prefix.
`tools/ci/delivery/acceptance/acquisition.py:44` requires `v<major>.<minor>.<patch>`
(optionally a pre-release suffix).

## Goals / Non-Goals

Goals: state in the release guide that `journey_previous` entries are tag names with the
`v` prefix. Non-goals: changing the workflow input or its validation.

## Decisions

- The guide names the accepted form, with one example, beside the existing sentence.

## Preconditions

- None; documentation text only.

## Risks / Trade-offs

- None; the sentence only makes the existing validation visible.
