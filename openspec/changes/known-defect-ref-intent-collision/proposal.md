# Proposal

## Why

A Git ref transaction refused with `git_effect_cas_rejected` names no cause. On 2026-12-11 a lane
retirement in `dmgr` removed its worktree, then failed its ref deletion with that code while another
ETHOS executor was deleting fourteen work-lane refs in the same repository, one every ten seconds;
running `ethos lane retire recover` seven minutes later passed in seven seconds. The refusal that
survives is one code for every nonzero exit of `git update-ref --stdin -z`, and no entry under
`defects/` says so, nor that `claim_ref_intent` reads a directory every lane shares.

## What Changes

- One entry is added under `defects/` in the YAML front matter form:
  `shared-ref-intent-refuses-an-unrelated-deletion`. It states what a person sees, the two carriers
  that produce the same shape (a held ref lock, and one unreadable intent file in a directory every
  lane shares), what was reproduced, and the workaround.
- Its `since` is `v0.2.0-alpha.5`: `0f8e50263` introduced `ref_intent_payload_invalid` in
  `_select_intent`, and `git tag --contains 0f8e50263` begins at that tag.

Not breaking: no command, gate, test or shipped file reads `defects/`.

Out of scope: repairing either carrier — the selection that reads before it locks, and the single
code for every native exit — which needs its own Change. Also out of scope: changing the entry form
set by `defect-entry-headers`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added.
- `CHANGELOG.md`: one line under Changed.
