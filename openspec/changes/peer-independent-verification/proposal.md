# Proposal

## Why

The owner asked on 2026-11-24 (R-25) whether a change that splits checks between the two Forges
satisfies the principle that the remotes stand independent of each other, and said every
governed repository has the same question. He confirmed on 2026-11-25 that neither Forge's
verdict may rest on a check that ran only on the other, that one verification per Forge holds,
and that the only allowed asymmetry is x86 Linux on GitHub beside arm on GitLab.

Accepted requirements already say that on each Forge a repository's CI runs ETHOS's full proof
(`repository-paradigm`: A governed repository proves its CI with ETHOS), that only a job's own
full proof counts, and that an unsupported platform combination does not inherit another
platform's proof (`distribution`). What no text states is the peer-independence rule itself
across check classes, or the one allowed asymmetry. ETHOS declares two publication peers today.

## What Changes

- The paradigm states the peer-independence rule: no peer's conclusion rests on a check that
  ran only on the other peer; the x86 Linux allowance on GitHub is the one named exception.
  This Change does not decide which matrix each peer owes, nor whether a repository may declare
  less on one peer (some do today); it only forbids borrowing the other peer's checks.
- The rule text names what a product check reads to report or refuse an asymmetry, and leaves
  that check, its report and its refusal to a separate product Change for the base development
  role (product code) to implement after the active lanes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (the CI paradigm's peer rule) and `distribution` where the accepted
verification requirements meet it. `skip_specs: true` while this is a draft.

## Impact

The paradigm rule text and the CI model's declaration. The asymmetry check, its report and its
refusal are product code and belong to a product Change; this Change carries the rule only.
