# Design

## Context

`src/ethos/contracts/codes/gaps.toml` gives every gap code the product can report one row with an
owner, and `tests/architecture/test_gap_registry.py` checks both directions: every raised code has a
row, and every row names a code some source literal carries (or is marked `reserved` on purpose).

The review fix `78014bd15` removed this guard from
`src/ethos/adapters/mutation/accepted/release.py::promote_release`, deliberately: it refused a
tagged apply whose effects had already landed. That `require(...)` was the only raise site of
`release_effect_evidence_missing`, and the row registered by `a9f798109` remained, so the registry
now names a refusal no code path can emit. The full proof on `e3a595779` fails exactly that check.

## Goals / Non-Goals

Goal: the registry names exactly the codes the product can report, so the architecture test passes
on the tree as it is.

Non-goals: restoring the guard, which would re-block a tagged apply that stands on its own
evidence; and no change to the registry format or to the test.

## Decisions

Remove the row.

Rejected alternatives:

- **Restore the `require`.** Its removal is the intended behaviour of `78014bd15`; bringing it back
  to satisfy the registry would reverse an answered review finding.
- **Mark the row `reserved = true`.** `reserved` exists for codes planned but not yet raised; this
  one is deliberately retired, and keeping its name in the vocabulary would invite a second
  refusal with a different meaning under an old name.

## Risks / Trade-offs

A restored or future guard that wants this refusal must register its code again, and the same
architecture test will demand it. That is the check working as intended, not a cost of this change.
